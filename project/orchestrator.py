"""
orchestrator.py - BrainX Hybrid Brain Controller (FAST VERSION)
================================================================
Speed optimizations:
1. Groq answer streams back immediately (no waiting for full response)
2. BrainX generation runs with reduced tokens (faster CPU inference)
3. Knowledge base saving runs in background thread (non-blocking)
4. Model stays loaded in memory (no reload per request)
5. Pair count cached in memory (no file read per request)
"""

from __future__ import annotations
import os
import uuid
import json
import torch
import asyncio
import threading
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).parent / ".env")

BRAIN_FILE      = "brain.pth"
TOKENIZER_FILE  = "tokenizer.json"
KB_FILE         = "data/knowledge_base.jsonl"
DEVICE          = "cuda" if torch.cuda.is_available() else "cpu"

MIN_PAIRS_TO_ATTEMPT = 1000
MIN_QUALITY_SCORE    = 0.85

_session_history: dict[str, list] = {}


class Orchestrator:

    def __init__(self, groq_api_key: str | None = None):
        self.model     = None
        self.tokenizer = None
        self.teacher   = None

        # Cache pair count in memory — no file read per request
        self._cached_pair_count = 0
        self._count_lock        = threading.Lock()

        self._load_brainx()

        try:
            from groq_teacher import GroqTeacher
            self.teacher = GroqTeacher(api_key=groq_api_key)
            # Sync cached count with teacher
            self._cached_pair_count = self.teacher._pair_count
            print("[Orchestrator] Groq teacher connected.")
        except Exception as e:
            print(f"[Orchestrator] Groq teacher unavailable: {e}")
            # Count from file as fallback
            self._cached_pair_count = self._count_pairs_from_file()

        mode = "SMART MODE ✓" if self._check_if_ready() else f"LEARNING MODE ({self._cached_pair_count}/{MIN_PAIRS_TO_ATTEMPT} pairs)"
        print(f"[Orchestrator] Mode: {mode}")

    # ──────────────────────────────────────────────────────────────────────────
    # PUBLIC
    # ──────────────────────────────────────────────────────────────────────────

    def chat(self, user_msg: str, session_id: str | None = None) -> dict:
        session_id = session_id or str(uuid.uuid4())[:8]
        self._append_history(session_id, "user", user_msg)
        context    = self._get_context(session_id)

        if not self._check_if_ready():
            return self._learning_mode_response(user_msg, session_id)
        else:
            return self._smart_mode_response(user_msg, session_id, context)

    def record_feedback(self, session_id: str, user_msg: str,
                        ai_reply: str, rating: int):
        if not self.teacher:
            return
        # Run feedback save in background — don't block response
        t = threading.Thread(
            target=self.teacher.learn_from_pair,
            args=(user_msg, ai_reply),
            kwargs={"source": "user_feedback", "rating": rating},
            daemon=True
        )
        t.start()
        label = "👍 Good" if rating == 1 else "👎 Bad"
        print(f"[Orchestrator] {label} feedback queued.")

    def get_stats(self) -> dict:
        pair_count   = self._cached_pair_count
        brainx_ready = self._check_if_ready()
        remaining    = max(0, MIN_PAIRS_TO_ATTEMPT - pair_count)
        percent      = min(100, int((pair_count / MIN_PAIRS_TO_ATTEMPT) * 100))

        stats = {
            "mode":             "SMART MODE" if brainx_ready else "LEARNING MODE",
            "model_loaded":     self.model is not None,
            "device":           DEVICE,
            "groq_ready":       self.teacher is not None,
            "pair_count":       pair_count,
            "pairs_needed":     MIN_PAIRS_TO_ATTEMPT,
            "pairs_remaining":  remaining,
            "progress_pct":     percent,
            "brainx_ready":     brainx_ready,
        }
        if self.model:
            stats["model_params"] = f"{sum(p.numel() for p in self.model.parameters()) / 1e6:.1f}M"
        if self.teacher:
            stats.update(self.teacher.get_stats())
        return stats

    # ──────────────────────────────────────────────────────────────────────────
    # PHASE 1 — Learning Mode (fast: Groq only, save in background)
    # ──────────────────────────────────────────────────────────────────────────

    def _learning_mode_response(self, user_msg: str, session_id: str) -> dict:
        pair_count = self._cached_pair_count
        remaining  = max(0, MIN_PAIRS_TO_ATTEMPT - pair_count)
        percent    = min(100, int((pair_count / MIN_PAIRS_TO_ATTEMPT) * 100))

        print(f"[Orchestrator] LEARNING MODE {pair_count}/{MIN_PAIRS_TO_ATTEMPT} ({percent}%)")

        if not self.teacher:
            return self._error_response(session_id, pair_count,
                                        "Groq API key missing. Check your .env file.")

        try:
            # Ask Groq — fast call, max_tokens already set to 512 in groq_teacher
            groq_reply = self.teacher.ask_teacher(user_msg)

            # Save to knowledge base in background — response returns immediately
            threading.Thread(
                target=self._save_and_learn,
                args=(user_msg, groq_reply),
                daemon=True
            ).start()

            self._append_history(session_id, "assistant", groq_reply)

            return {
                "reply":      groq_reply,
                "source":     "groq_learning",
                "session_id": session_id,
                "learning":   True,
                "quality":    0.0,
                "mode":       "LEARNING MODE",
                "progress":   f"{pair_count}/{MIN_PAIRS_TO_ATTEMPT} pairs — {remaining} more to unlock BrainX",
            }

        except Exception as e:
            print(f"[Orchestrator] Groq error: {e}")
            return self._error_response(session_id, pair_count, str(e))

    def _save_and_learn(self, question: str, answer: str):
        """Background task: save pair + update cached count."""
        try:
            self.teacher.learn_from_pair(question, answer, source="groq")
            with self._count_lock:
                self._cached_pair_count = self.teacher._pair_count
        except Exception as e:
            print(f"[Orchestrator] Background save failed: {e}")

    # ──────────────────────────────────────────────────────────────────────────
    # PHASE 2 — Smart Mode (BrainX first, Groq assist if needed)
    # ──────────────────────────────────────────────────────────────────────────

    def _smart_mode_response(self, user_msg: str, session_id: str,
                              context: str) -> dict:
        pair_count     = self._cached_pair_count
        brainx_reply   = None
        brainx_quality = 0.0

        if self.model and self.tokenizer:
            try:
                brainx_reply   = self._generate_brainx(user_msg, context)
                brainx_quality = self._score_reply(user_msg, brainx_reply)
                print(f"[Orchestrator] BrainX quality={brainx_quality:.2f}")
            except Exception as e:
                print(f"[Orchestrator] BrainX error: {e}")

        # BrainX confident → return immediately
        if brainx_quality >= MIN_QUALITY_SCORE and brainx_reply:
            self._append_history(session_id, "assistant", brainx_reply)
            return {
                "reply":      brainx_reply,
                "source":     "brainx",
                "session_id": session_id,
                "learning":   False,
                "quality":    round(brainx_quality, 2),
                "mode":       "SMART MODE",
                "progress":   f"BrainX answered independently ✓ ({pair_count} pairs learned)",
            }

        # BrainX not confident → ask Groq, save in background
        if self.teacher:
            try:
                groq_reply = self.teacher.ask_teacher(user_msg)

                # Save in background — don't block response
                threading.Thread(
                    target=self._save_and_learn,
                    args=(user_msg, groq_reply),
                    daemon=True
                ).start()

                self._append_history(session_id, "assistant", groq_reply)
                return {
                    "reply":      groq_reply,
                    "source":     "groq_assist",
                    "session_id": session_id,
                    "learning":   True,
                    "quality":    round(brainx_quality, 2),
                    "mode":       "SMART MODE",
                    "progress":   f"BrainX learning this topic ({pair_count} pairs so far)",
                }
            except Exception as e:
                print(f"[Orchestrator] Groq assist failed: {e}")

        fallback = brainx_reply or "I'm still learning. Please try again soon!"
        self._append_history(session_id, "assistant", fallback)
        return {
            "reply":      fallback,
            "source":     "brainx_fallback",
            "session_id": session_id,
            "learning":   False,
            "quality":    round(brainx_quality, 2),
            "mode":       "SMART MODE",
            "progress":   f"{pair_count} pairs learned",
        }

    # ──────────────────────────────────────────────────────────────────────────
    # BrainX Generation (optimized for speed)
    # ──────────────────────────────────────────────────────────────────────────

    def _load_brainx(self):
        if Path(BRAIN_FILE).exists() and Path(TOKENIZER_FILE).exists():
            try:
                from model import GPTModel
                from tokenizer import TokenizerWrapper
                self.model     = GPTModel.load(BRAIN_FILE, DEVICE)
                self.model.eval()
                # Optimize model for inference speed
                if DEVICE == "cpu":
                    torch.set_num_threads(max(1, os.cpu_count() or 1))
                self.tokenizer = TokenizerWrapper(TOKENIZER_FILE)
                params = sum(p.numel() for p in self.model.parameters())
                print(f"[Orchestrator] BrainX loaded: {params/1e6:.1f}M params on {DEVICE}")
            except Exception as e:
                print(f"[Orchestrator] Could not load model: {e}")
        else:
            print("[Orchestrator] No trained brain yet — Groq-only mode.")

    def _generate_brainx(self, question: str, context: str = "") -> str:
        prompt = f"Question: {question}\nAnswer:"
        if context:
            prompt = f"{context}\nQuestion: {question}\nAnswer:"

        ids = self.tokenizer.encode(prompt, add_special=False)
        # Use smaller context window for speed
        ids = ids[-(min(256, self.model.cfg.max_seq_len) - 60):]

        input_tensor = torch.tensor([ids], dtype=torch.long).to(DEVICE)

        with torch.no_grad():
            output = self.model.generate(
                input_tensor,
                max_new_tokens=60,   # Reduced from 80 → much faster
                temperature=0.7,
                top_k=30,            # Reduced from 40 → faster sampling
            )

        new_ids = output[0][len(ids):].tolist()
        reply   = self.tokenizer.decode(new_ids)
        reply   = reply.split("Question:")[0].split("\n\n\n")[0].strip()
        return reply if len(reply) > 10 else ""

    def _score_reply(self, question: str, reply: str) -> float:
        if not reply or len(reply) < 20:
            return 0.0

        words = reply.lower().split()
        if len(words) < 10:
            return 0.0

        unique_ratio = len(set(words)) / len(words)
        if unique_ratio < 0.5:
            return 0.0
        if unique_ratio < 0.6:
            return 0.1

        single_chars = sum(1 for w in words if len(w) == 1)
        if single_chars / len(words) > 0.2:
            return 0.0

        alpha_ratio = sum(c.isalpha() or c.isspace() for c in reply) / len(reply)
        if alpha_ratio < 0.75:
            return 0.0

        score = 0.4
        if len(words) > 20:  score += 0.1
        if len(words) > 40:  score += 0.1
        if reply.strip()[-1] in ".!?": score += 0.1

        stopwords = {"i","you","the","a","an","is","it","to","of","and",
                     "or","in","on","at","be","was","are","with","this","that"}
        meaningful = [w for w in words if w not in stopwords and len(w) > 3]
        if len(meaningful) >= 8:  score += 0.1
        if len(meaningful) >= 15: score += 0.1

        q_words = set(question.lower().split()) - stopwords
        overlap = sum(1 for w in q_words if w in reply.lower())
        score  += min(overlap * 0.05, 0.1)

        return max(0.0, min(1.0, score))

    # ──────────────────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────────────────

    def _check_if_ready(self) -> bool:
        if self._cached_pair_count < MIN_PAIRS_TO_ATTEMPT:
            return False
        if not Path(BRAIN_FILE).exists():
            return False
        if self.model is None:
            return False
        return True

    def _count_pairs_from_file(self) -> int:
        kb = Path(KB_FILE)
        if not kb.exists():
            return 0
        count = 0
        with open(kb, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    count += 1
        return count

    def _error_response(self, session_id: str, pair_count: int,
                        msg: str) -> dict:
        return {
            "reply":      msg,
            "source":     "error",
            "session_id": session_id,
            "learning":   False,
            "quality":    0.0,
            "mode":       "LEARNING MODE",
            "progress":   f"{pair_count}/{MIN_PAIRS_TO_ATTEMPT} pairs collected",
        }

    def _get_context(self, session_id: str, turns: int = 2) -> str:
        # Reduced from 3 turns to 2 — less tokens = faster generation
        history = _session_history.get(session_id, [])
        recent  = history[-(turns * 2):]
        lines   = []
        for h in recent:
            role = "User" if h["role"] == "user" else "Assistant"
            # Truncate long history entries to save tokens
            content = h["content"][:200]
            lines.append(f"{role}: {content}")
        return "\n".join(lines)

    def _append_history(self, session_id: str, role: str, content: str):
        if session_id not in _session_history:
            _session_history[session_id] = []
        _session_history[session_id].append({
            "role":      role,
            "content":   content,
            "timestamp": datetime.utcnow().isoformat(),
        })
        _session_history[session_id] = _session_history[session_id][-50:]
