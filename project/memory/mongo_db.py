"""
memory/mongo_db.py - Short-term Chat History using MongoDB
Stores full conversation history, feedback, and training data.
Falls back to SQLite if MongoDB is not available.
"""

from __future__ import annotations
import time
import json
import os
import sqlite3

try:
    from pymongo import MongoClient
    MONGO_AVAILABLE = True
except ImportError:
    MONGO_AVAILABLE = False

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "ai_assistant"
SQLITE_PATH = "./fallback.db"


# ──────────────────────────────────────────────
# SQLite fallback (zero-dependency)
# ──────────────────────────────────────────────
class SQLiteFallback:
    def __init__(self, path: str = SQLITE_PATH):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self._setup()

    def _setup(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT, user_msg TEXT, ai_reply TEXT,
                timestamp REAL, metadata TEXT
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT, user_msg TEXT, ai_reply TEXT,
                rating INTEGER, timestamp REAL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS training_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_msg TEXT, ai_reply TEXT, source TEXT, timestamp REAL
            )
        """)
        self.conn.commit()

    def insert(self, table: str, doc: dict):
        c = self.conn.cursor()
        keys = list(doc.keys())
        values = [json.dumps(v) if isinstance(v, (dict, list)) else v for v in doc.values()]
        placeholders = ", ".join(["?"] * len(keys))
        col_names = ", ".join(keys)
        c.execute(f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})", values)
        self.conn.commit()

    def find(self, table: str, filters: dict = None, limit: int = 50) -> list[dict]:
        c = self.conn.cursor()
        query = f"SELECT * FROM {table}"
        params = []
        if filters:
            conditions = " AND ".join([f"{k}=?" for k in filters])
            query += f" WHERE {conditions}"
            params = list(filters.values())
        query += f" ORDER BY id DESC LIMIT {limit}"
        c.execute(query, params)
        rows = c.fetchall()
        col_names = [desc[0] for desc in c.description]
        return [dict(zip(col_names, row)) for row in rows]


# ──────────────────────────────────────────────
# Main Memory DB class
# ──────────────────────────────────────────────
class ChatMemory:
    """
    Unified interface for chat history, feedback, and training data.
    Uses MongoDB if available, otherwise SQLite.
    """

    def __init__(self):
        if MONGO_AVAILABLE:
            try:
                self.client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
                self.client.server_info()  # ping
                self.db = self.client[DB_NAME]
                self.backend = "mongo"
                print(f"[ChatMemory] Connected to MongoDB at {MONGO_URI}")
            except Exception:
                MONGO_AVAILABLE_local = False
                self._init_sqlite()
        else:
            self._init_sqlite()

    def _init_sqlite(self):
        self.sqlite = SQLiteFallback()
        self.backend = "sqlite"
        print("[ChatMemory] Using SQLite fallback.")

    # ──────────────────────────────────────────
    # Chat history
    # ──────────────────────────────────────────
    def save_chat(self, session_id: str, user_msg: str, ai_reply: str, metadata: dict = None):
        doc = {
            "session_id": session_id,
            "user_msg": user_msg,
            "ai_reply": ai_reply,
            "timestamp": time.time(),
            "metadata": metadata or {},
        }
        self._insert("chats", doc)

    def get_history(self, session_id: str, limit: int = 20) -> list[dict]:
        return self._find("chats", {"session_id": session_id}, limit)

    # ──────────────────────────────────────────
    # Feedback
    # ──────────────────────────────────────────
    def save_feedback(self, session_id: str, user_msg: str, ai_reply: str, rating: int):
        """rating: 1 = thumbs up, -1 = thumbs down"""
        doc = {
            "session_id": session_id,
            "user_msg": user_msg,
            "ai_reply": ai_reply,
            "rating": rating,
            "timestamp": time.time(),
        }
        self._insert("feedback", doc)

    def get_positive_feedback(self, limit: int = 500) -> list[dict]:
        return self._find("feedback", {"rating": 1}, limit)

    # ──────────────────────────────────────────
    # Training data
    # ──────────────────────────────────────────
    def save_training_pair(self, user_msg: str, ai_reply: str, source: str = "approved"):
        doc = {
            "user_msg": user_msg,
            "ai_reply": ai_reply,
            "source": source,
            "timestamp": time.time(),
        }
        self._insert("training_data", doc)

    def get_training_data(self, limit: int = 10000) -> list[dict]:
        return self._find("training_data", {}, limit)

    def export_training_file(self, path: str = "data.txt"):
        """Export training data as 'User: ...\nAI: ...' pairs."""
        records = self.get_training_data()
        with open(path, "w", encoding="utf-8") as f:
            for r in records:
                f.write(f"User: {r['user_msg']}\nAI: {r['ai_reply']}\n\n")
        print(f"[ChatMemory] Exported {len(records)} training pairs → {path}")

    # ──────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────
    def _insert(self, collection: str, doc: dict):
        if self.backend == "mongo":
            self.db[collection].insert_one(doc)
        else:
            # Flatten metadata for SQLite
            flat_doc = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v)
                        for k, v in doc.items()}
            self.sqlite.insert(collection, flat_doc)

    def _find(self, collection: str, filters: dict, limit: int) -> list[dict]:
        if self.backend == "mongo":
            cursor = self.db[collection].find(filters).sort("timestamp", -1).limit(limit)
            return list(cursor)
        else:
            # For SQLite, only pass simple string/int filters
            simple = {k: v for k, v in filters.items() if isinstance(v, (str, int, float))}
            return self.sqlite.find(collection, simple, limit)


# ──────────────────────────────────────────────
if __name__ == "__main__":
    mem = ChatMemory()
    mem.save_chat("session_1", "Hello!", "Hi there! How can I help?")
    history = mem.get_history("session_1")
    for h in history:
        print(h.get("user_msg"), "→", h.get("ai_reply"))
