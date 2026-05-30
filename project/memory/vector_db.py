"""
memory/vector_db.py - Long-term Memory using ChromaDB
Stores and retrieves conversation turns via semantic embedding search.
"""

from __future__ import annotations
import hashlib
import time

try:
    import chromadb
    from chromadb.utils import embedding_functions
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False


class VectorMemory:
    """
    Wraps ChromaDB for semantic long-term memory.
    Falls back to simple in-memory list if ChromaDB is not installed.
    """

    COLLECTION = "ai_memory"

    def __init__(self, persist_dir: str = "./chroma_db"):
        self.persist_dir = persist_dir
        self._fallback: list[dict] = []  # used when ChromaDB unavailable

        if CHROMA_AVAILABLE:
            self.client = chromadb.PersistentClient(path=persist_dir)
            self.embed_fn = embedding_functions.DefaultEmbeddingFunction()
            self.collection = self.client.get_or_create_collection(
                name=self.COLLECTION,
                embedding_function=self.embed_fn,
            )
            print(f"[VectorMemory] ChromaDB ready at {persist_dir}")
        else:
            print("[VectorMemory] ChromaDB not installed — using in-memory fallback.")

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────
    def store(self, user_msg: str, ai_reply: str, metadata: dict | None = None):
        """Save a Q&A pair to long-term memory."""
        doc = f"User: {user_msg}\nAI: {ai_reply}"
        doc_id = hashlib.md5((doc + str(time.time())).encode()).hexdigest()
        meta = metadata or {}
        meta["timestamp"] = time.time()

        if CHROMA_AVAILABLE:
            self.collection.add(documents=[doc], ids=[doc_id], metadatas=[meta])
        else:
            self._fallback.append({"id": doc_id, "doc": doc, "meta": meta})

    def retrieve(self, query: str, top_k: int = 3) -> list[str]:
        """Return the most semantically similar past interactions."""
        if CHROMA_AVAILABLE:
            results = self.collection.query(query_texts=[query], n_results=top_k)
            return results["documents"][0] if results["documents"] else []
        # Fallback: simple keyword overlap ranking
        scored = []
        q_words = set(query.lower().split())
        for item in self._fallback:
            doc_words = set(item["doc"].lower().split())
            score = len(q_words & doc_words)
            scored.append((score, item["doc"]))
        scored.sort(reverse=True)
        return [doc for _, doc in scored[:top_k]]

    def clear(self):
        """Delete all stored memories."""
        if CHROMA_AVAILABLE:
            self.client.delete_collection(self.COLLECTION)
            self.collection = self.client.get_or_create_collection(
                name=self.COLLECTION,
                embedding_function=self.embed_fn,
            )
        else:
            self._fallback.clear()
        print("[VectorMemory] Cleared.")


# ──────────────────────────────────────────────
if __name__ == "__main__":
    mem = VectorMemory()
    mem.store("What is AI?", "AI is the simulation of human intelligence.")
    mem.store("Explain neural networks.", "Neural networks are layers of connected nodes.")
    results = mem.retrieve("Tell me about artificial intelligence")
    for r in results:
        print(r)
        print("---")
