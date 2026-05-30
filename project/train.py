"""
train.py - BrainX Training Pipeline
=====================================
THREE training modes:

1. SCRATCH:      python train.py --mode scratch
   - Trains a fresh GPT on data/knowledge_base.jsonl
   - Use after collecting 1000+ Q&A pairs from Groq

2. INCREMENTAL:  python train.py --mode incremental
   - Fine-tunes existing brain.pth on new knowledge
   - Run this periodically (daily/weekly)

3. COLLECT:      python train.py --mode collect --questions 500
   - Auto-generates diverse Q&A pairs using Groq
   - Builds your training dataset without manual effort

4. LIVE:         Live training happens automatically inside groq_teacher.py
   - Every 5 new conversations → micro-finetune step
"""

from __future__ import annotations
import os
import json
import math
import time
import torch
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from pathlib import Path

from model import GPTModel, ModelConfig
from tokenizer import TokenizerWrapper, train_tokenizer, TOKENIZER_PATH

# ── Config ────────────────────────────────────────────────
KB_FILE    = "data/knowledge_base.jsonl"
MODEL_FILE = "brain.pth"
BATCH_SIZE = 8 if torch.cuda.is_available() else 2
SEQ_LEN    = 512 if torch.cuda.is_available() else 256
EPOCHS     = 3
LR         = 2e-4
GRAD_CLIP  = 1.0
DEVICE     = "cuda" if torch.cuda.is_available() else "cpu"

# Diverse seed questions for auto-collection
SEED_QUESTIONS = [
    # Science
    "What is quantum entanglement?",
    "How does DNA replication work?",
    "Explain the theory of relativity simply.",
    "What causes black holes?",
    "How does the immune system fight viruses?",
    # Technology
    "How does machine learning work?",
    "What is a neural network?",
    "Explain how the internet works.",
    "What is blockchain technology?",
    "How do LLMs like GPT work?",
    # Math
    "What is the Pythagorean theorem?",
    "Explain calculus in simple terms.",
    "What is a prime number?",
    "How does Fibonacci sequence work?",
    # History
    "Why did World War 2 start?",
    "What caused the fall of the Roman Empire?",
    "Who was Nikola Tesla?",
    # Reasoning
    "What is the trolley problem?",
    "Explain Occam's razor.",
    "What is the difference between correlation and causation?",
    # Coding
    "What is object-oriented programming?",
    "Explain recursion with an example.",
    "What is a REST API?",
    "How does garbage collection work?",
    # General knowledge
    "How does photosynthesis work?",
    "What is the greenhouse effect?",
    "How do vaccines work?",
    "What is inflation?",
    "How does a jet engine work?",
]


# ──────────────────────────────────────────────
# Dataset
# ──────────────────────────────────────────────
class QADataset(Dataset):
    """
    Loads Q&A pairs from JSONL and converts to token sequences.
    Format: "Question: <q>\nAnswer: <a>"
    """

    def __init__(self, pairs: list[dict], tokenizer: TokenizerWrapper, seq_len: int):
        self.samples  = []
        self.seq_len  = seq_len

        for p in pairs:
            if p.get("rating", 1) < 0:
                continue  # Skip negatively rated pairs
            text = f"Question: {p['question'].strip()}\nAnswer: {p['answer'].strip()}"
            ids  = tokenizer.encode(text, add_special=True)
            if len(ids) > seq_len + 1:
                ids = ids[:seq_len + 1]
            if len(ids) >= 4:
                self.samples.append(ids)

        print(f"[Dataset] {len(self.samples)} usable Q&A sequences loaded.")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        ids = self.samples[idx]
        # Pad to seq_len
        pad_len = self.seq_len + 1 - len(ids)
        ids     = ids + [0] * pad_len
        x = torch.tensor(ids[:-1], dtype=torch.long)
        y = torch.tensor(ids[1:],  dtype=torch.long)
        return x, y


def load_pairs(path: str = KB_FILE) -> list[dict]:
    """Load all Q&A pairs from knowledge base."""
    if not Path(path).exists():
        print(f"[Train] No knowledge base at {path}. Run collect mode first.")
        return []
    pairs = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    pairs.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    print(f"[Train] Loaded {len(pairs)} pairs from knowledge base.")
    return pairs


# ──────────────────────────────────────────────
# Training loop
# ──────────────────────────────────────────────
def train(mode: str = "incremental"):
    print(f"[Train] Device: {DEVICE} | Mode: {mode}")

    # 1. Build tokenizer from knowledge base if missing
    if not Path(TOKENIZER_PATH).exists():
        print("[Train] Training tokenizer on knowledge base...")
        _build_tokenizer_from_kb()

    tokenizer = TokenizerWrapper()

    # 2. Load pairs
    pairs = load_pairs()
    if len(pairs) < 10:
        print("[Train] Not enough data yet! Run: python train.py --mode collect")
        print("[Train] Or chat a few times to build knowledge base.")
        return

    # 3. Dataset
    dataset  = QADataset(pairs, tokenizer, SEQ_LEN)
    if len(dataset) == 0:
        print("[Train] No valid sequences. Add more Q&A pairs.")
        return

    split    = int(0.9 * len(dataset))
    train_ds = torch.utils.data.Subset(dataset, range(split))
    val_ds   = torch.utils.data.Subset(dataset, range(split, len(dataset)))

    train_dl = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True,  drop_last=True)
    val_dl   = DataLoader(val_ds,   batch_size=BATCH_SIZE, shuffle=False, drop_last=False)
    print(f"[Train] {len(train_ds)} train / {len(val_ds)} val sequences")

    # 4. Model
    if mode == "incremental" and Path(MODEL_FILE).exists():
        model = GPTModel.load(MODEL_FILE, DEVICE)
        print("[Train] Incremental: fine-tuning existing brain.")
    else:
        cfg   = ModelConfig(vocab_size=tokenizer.vocab_size)
        model = GPTModel(cfg).to(DEVICE)
        params = sum(p.numel() for p in model.parameters())
        print(f"[Train] New model: {params/1e6:.1f}M parameters")

    # 5. Optimizer + scheduler
    optimizer = AdamW(model.parameters(), lr=LR, weight_decay=0.01)
    total_steps = EPOCHS * len(train_dl)
    scheduler   = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=total_steps)

    # 6. Training loop
    best_val  = float('inf')
    step      = 0

    for epoch in range(1, EPOCHS + 1):
        model.train()
        epoch_loss = 0.0

        for x, y in train_dl:
            x, y = x.to(DEVICE), y.to(DEVICE)
            _, loss = model(x, y)
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), GRAD_CLIP)
            optimizer.step()
            scheduler.step()
            epoch_loss += loss.item()
            step       += 1

            if step % 100 == 0:
                val_loss = _evaluate(model, val_dl, DEVICE)
                ppl      = math.exp(min(val_loss, 20))
                print(f"  Step {step}: train={loss.item():.4f}  val={val_loss:.4f}  ppl={ppl:.1f}")
                if val_loss < best_val:
                    best_val = val_loss
                    model.save(MODEL_FILE)
                    print(f"  ✓ Best saved (val={val_loss:.4f})")
                model.train()

        avg = epoch_loss / len(train_dl)
        print(f"[Epoch {epoch}/{EPOCHS}] avg_loss={avg:.4f}")

    model.save(MODEL_FILE)
    print(f"[Train] Complete! Model saved to {MODEL_FILE}")
    print(f"[Train] Best validation loss: {best_val:.4f}")


@torch.no_grad()
def _evaluate(model, dl, device) -> float:
    model.eval()
    total, count = 0.0, 0
    for x, y in dl:
        x, y = x.to(device), y.to(device)
        _, loss = model(x, y)
        total += loss.item()
        count += 1
    return total / max(count, 1)


def _build_tokenizer_from_kb():
    """Build a text file from KB for tokenizer training."""
    pairs = load_pairs()
    tmp   = "data/tokenizer_corpus.txt"
    Path("data").mkdir(exist_ok=True)
    with open(tmp, "w", encoding="utf-8") as f:
        for p in pairs:
            f.write(f"Question: {p['question']}\nAnswer: {p['answer']}\n\n")
    train_tokenizer([tmp])
    os.remove(tmp)


# ──────────────────────────────────────────────
# Auto-collect mode: Ask Groq 500+ seed questions
# ──────────────────────────────────────────────
def collect_dataset(num_questions: int = 200):
    """
    Auto-build training dataset by asking Groq seed questions.
    Run this once to bootstrap BrainX's knowledge.
    """
    from groq_teacher import GroqTeacher
    teacher  = GroqTeacher()
    Path("data").mkdir(exist_ok=True)

    questions = SEED_QUESTIONS.copy()

    # Extend with variations
    variations = [
        f"Explain {q.replace('What is ', '').replace('?', '')} in detail."
        for q in SEED_QUESTIONS[:15]
    ] + [
        f"Give an example of {q.replace('What is ', '').replace('?', '')}."
        for q in SEED_QUESTIONS[:15]
    ]
    questions.extend(variations)

    # Trim to requested count
    questions = questions[:num_questions]

    print(f"[Collect] Collecting {len(questions)} Q&A pairs from Groq...")
    print("[Collect] This builds BrainX's training brain. Please wait.\n")

    success = 0
    for i, q in enumerate(questions, 1):
        try:
            print(f"  [{i}/{len(questions)}] {q[:70]}")
            answer = teacher.ask_and_learn(q)
            success += 1
            time.sleep(0.3)   # Respect rate limits
        except Exception as e:
            print(f"  [!] Failed: {e}")
            time.sleep(2)

    print(f"\n[Collect] Done! Collected {success} pairs.")
    print("[Collect] Now run: python train.py --mode scratch")


# ──────────────────────────────────────────────
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="BrainX Training")
    parser.add_argument("--mode", choices=["scratch", "incremental", "collect"],
                        default="incremental")
    parser.add_argument("--questions", type=int, default=200,
                        help="Number of questions for collect mode")
    args = parser.parse_args()

    if args.mode == "collect":
        collect_dataset(args.questions)
    else:
        train(mode=args.mode)
