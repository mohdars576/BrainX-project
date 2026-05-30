"""
tokenizer.py - BPE Tokenizer using HuggingFace tokenizers library.
Trains on a text corpus, saves/loads tokenizer.json.
"""

import os
from tokenizers import Tokenizer, models, trainers, pre_tokenizers, decoders, processors


TOKENIZER_PATH = "tokenizer.json"
VOCAB_SIZE = 32000
SPECIAL_TOKENS = ["<pad>", "<unk>", "<bos>", "<eos>", "<sep>", "<mask>"]


def train_tokenizer(corpus_files: list, save_path: str = TOKENIZER_PATH, vocab_size: int = VOCAB_SIZE):
    """
    Train a BPE tokenizer on a list of text files.
    corpus_files: list of file paths containing plain text.
    """
    tokenizer = Tokenizer(models.BPE(unk_token="<unk>"))
    tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tokenizer.decoder = decoders.ByteLevel()
    tokenizer.post_processor = processors.ByteLevel(trim_offsets=False)

    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size,
        special_tokens=SPECIAL_TOKENS,
        min_frequency=2,
        show_progress=True,
    )

    tokenizer.train(files=corpus_files, trainer=trainer)
    tokenizer.save(save_path)
    print(f"[Tokenizer] Trained on {corpus_files} → saved to {save_path}")
    return tokenizer


def load_tokenizer(path: str = TOKENIZER_PATH) -> Tokenizer:
    """Load a pre-trained tokenizer from disk."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Tokenizer not found at '{path}'. "
            "Train one first with train_tokenizer()."
        )
    tok = Tokenizer.from_file(path)
    print(f"[Tokenizer] Loaded ← {path}")
    return tok


class TokenizerWrapper:
    """
    Convenience wrapper that exposes encode / decode
    and special-token IDs.
    """

    def __init__(self, path: str = TOKENIZER_PATH):
        self.tok = load_tokenizer(path)
        self.pad_id = self.tok.token_to_id("<pad>")
        self.bos_id = self.tok.token_to_id("<bos>")
        self.eos_id = self.tok.token_to_id("<eos>")
        self.unk_id = self.tok.token_to_id("<unk>")

    @property
    def vocab_size(self) -> int:
        return self.tok.get_vocab_size()

    def encode(self, text: str, add_special: bool = True) -> list[int]:
        """Return list of token IDs, optionally wrapped with <bos>/<eos>."""
        ids = self.tok.encode(text).ids
        if add_special:
            ids = [self.bos_id] + ids + [self.eos_id]
        return ids

    def decode(self, ids: list[int], skip_special: bool = True) -> str:
        """Convert token IDs back to a string."""
        if skip_special:
            special = {self.pad_id, self.bos_id, self.eos_id, self.unk_id}
            ids = [i for i in ids if i not in special]
        return self.tok.decode(ids)

    def encode_batch(self, texts: list[str]) -> list[list[int]]:
        return [self.encode(t) for t in texts]

    def decode_batch(self, batch: list[list[int]]) -> list[str]:
        return [self.decode(ids) for ids in batch]


# ──────────────────────────────────────────────
# CLI helper: python tokenizer.py train <file1> [file2 ...]
# ──────────────────────────────────────────────
if __name__ == "__main__":
    import sys

    if len(sys.argv) >= 3 and sys.argv[1] == "train":
        files = sys.argv[2:]
        train_tokenizer(files)
    else:
        print("Usage: python tokenizer.py train <corpus_file1> [corpus_file2 ...]")
