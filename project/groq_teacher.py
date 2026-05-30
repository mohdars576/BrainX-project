"""
groq_teacher.py - Fast Live Knowledge Distillation Engine
==========================================================
Speed optimizations:
1. ask_teacher() returns answer immediately — no waiting for save
2. learn_from_pair() is called separately in background thread
3. Groq API timeout reduced to 15s (was 30s)
4. max_tokens reduced to 400 (was 512) — faster Groq response
5. Live training runs in daemon thread — never blocks anything
"""

from __future__ import annotations
import os
import json
import torch
import requests
import threading
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).parent / ".env")

GROQ_API_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL     = "llama-3.3-70b-versatile"
KB_FILE        = "data/knowledge_base.jsonl"
BRAIN_FILE     = "brain.pth"
TOKENIZER_FILE = "tokenizer.json"

LIVE_TRAIN_EVERY = 5
LIVE_TRAIN_STEPS = 20
LIVE_LR          = 1e-5


class GroqTeacher:

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY not set! Add it to your .env file:\n"
                "GROQ_API_KEY=gsk_your_key_here\n"
                "Get a FREE key at: https://console.groq.com"
            )
        Path("data").mkdir(exist_ok=True)
        self._pair_count = self._count_existing_pairs()
        self._lock       = threading.Lock()
        print(f"[GroqTeacher] Ready. Knowledge pairs: {self._pair_count}")

    # ──────────────────────────────────────────────────────────────────────────
    # FAST: Ask Groq — returns answer immediately
    # ──────────────────────────────────────────────────────────────────────────

    def ask_teacher(self, question: str, system_prompt: str | None = None) -> str:
        """
        Ask Groq. Returns answer as fast as possible.
        Saving to knowledge base is done separately in background.
        """
        system = system_prompt or (
            "You are an expert AI assistant. Give clear, accurate answers. "
            "Be concise but complete. Explain step by step when needed."
        )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type":  "application/json",
        }
        payload = {
            "model":       GROQ_MODEL,
            "messages":    [
                {"role": "system", "content": system},
                {"role": "user",   "content": question},
            ],
            "max_tokens":  400,    # Reduced from 512 — faster response
            "temperature": 0.7,
        }

        try:
            resp = requests.post(
                GROQ_API_URL,
                headers=headers,
                json=payload,
                timeout=15         # Reduced from 30s — fail fast if Groq is slow
            )
            resp.raise_for_status()
            answer = resp.json()["choices"][0]["message"]["content"].strip()
            return answer

        except requests.exceptions.Timeout:
            raise Exception("Groq took too long. Try again.")
        except requests.exceptions.HTTPError as e:
            raise Exception(f"Groq API error: {e}")
        except Exception as e:
            raise Exception(f"Groq error: {e}")

    def learn_from_pair(self, question: str, answer: str,
                        source: str = "groq", rating: int = 1) -> dict:
        """
        Save Q&A pair to knowledge base.
        Triggers background mini-training every 5 pairs.
        """
        pair = {
            "question":  question,
            "answer":    answer,
            "source":    source,
            "rating":    rating,
            "timestamp": datetime.utcnow().isoformat(),
        }

        with self._lock:
            with open(KB_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(pair, ensure_ascii=False) + "\n")
            self._pair_count += 1
            current_count = self._pair_count

        print(f"[GroqTeacher] Saved pair #{current_count}: '{question[:50]}'")

        # Background mini-train every 5 pairs
        if current_count % LIVE_TRAIN_EVERY == 0:
            t = threading.Thread(target=self._live_train_step, daemon=True)
            t.start()
            print(f"[GroqTeacher] Background training started at pair #{current_count}")

        return pair

    def ask_and_learn(self, question: str) -> str:
        """Ask + save in one call. Used by orchestrator learning mode."""
        answer = self.ask_teacher(question)
        self.learn_from_pair(question, answer, source="groq")
        return answer

    def get_stats(self) -> dict:
        pairs = self._load_recent_pairs(n=100000)
        return {
            "total_pairs":    len(pairs),
            "groq_sourced":   sum(1 for p in pairs if p.get("source") == "groq"),
            "user_feedback":  sum(1 for p in pairs if p.get("source") == "user_feedback"),
            "manual_taught":  sum(1 for p in pairs if p.get("source") == "manual"),
            "positive_rated": sum(1 for p in pairs if p.get("rating", 1) > 0),
            "negative_rated": sum(1 for p in pairs if p.get("rating", 1) < 0),
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Background Live Training
    # ──────────────────────────────────────────────────────────────────────────

    def _live_train_step(self):
        try:
            import sys
            sys.path.insert(0, ".")
            from tokenizer import TokenizerWrapper
            from model import GPTModel

            device = "cuda" if torch.cuda.is_available() else "cpu"

            if not Path(BRAIN_FILE).exists():
                return

            model = GPTModel.load(BRAIN_FILE, device)
            model.train()
            tok   = TokenizerWrapper(TOKENIZER_FILE)

            pairs = self._load_recent_pairs(n=50)
            pairs = [p for p in pairs if p.get("rating", 1) > 0]
            recent = pairs[-LIVE_TRAIN_EVERY:]

            if not recent:
                return

            optimizer  = torch.optim.AdamW(model.parameters(),
                                           lr=LIVE_LR, weight_decay=0.01)
            total_loss = 0.0
            trained    = 0

            for pair in recent:
                text = f"Question: {pair['question']}\nAnswer: {pair['answer']}"
                ids  = tok.encode(text, add_special=True)
                if len(ids) < 4:
                    continue
                ids = ids[:model.cfg.max_seq_len - 1]
                x   = torch.tensor([ids[:-1]], dtype=torch.long).to(device)
                y   = torch.tensor([ids[1:]],  dtype=torch.long).to(device)
                for _ in range(LIVE_TRAIN_STEPS):
                    _, loss = model(x, y)
                    optimizer.zero_grad()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                    optimizer.step()
                    total_loss += loss.item()
                    trained    += 1

            model.save(BRAIN_FILE)
            avg = total_loss / max(trained, 1)
            print(f"[LiveTrain] ✓ Done — {trained} steps, loss={avg:.4f}")

        except Exception as e:
            print(f"[LiveTrain] Warning: {e}")

    # ──────────────────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────────────────

    def _load_recent_pairs(self, n: int = 100) -> list[dict]:
        if not Path(KB_FILE).exists():
            return []
        pairs = []
        with open(KB_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        pairs.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        return pairs[-n:]

    def _count_existing_pairs(self) -> int:
        if not Path(KB_FILE).exists():
            return 0
        count = 0
        with open(KB_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    count += 1
        return count
