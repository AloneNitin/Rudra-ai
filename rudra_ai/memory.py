"""SQLite conversation memory. Optional Fernet encryption at rest."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

class MemoryStore:
    def __init__(self, path="rudra_memory.sqlite3", key=None):
        self.path = str(path)
        self._fernet = None
        if key:
            try:
                from cryptography.fernet import Fernet
                self._fernet = Fernet(key.encode() if isinstance(key, str) else key)
            except ImportError as exc:
                raise RuntimeError("Install cryptography to enable encrypted memory") from exc
            except Exception as exc:
                raise ValueError("RUDRA_MEMORY_KEY must be a valid Fernet key") from exc
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY, role TEXT NOT NULL, content BLOB NOT NULL, created_at TEXT NOT NULL)")

    def _connect(self):
        return sqlite3.connect(self.path)

    def _encode(self, value):
        raw = value.encode("utf-8")
        return self._fernet.encrypt(raw) if self._fernet else raw

    def _decode(self, value):
        raw = self._fernet.decrypt(value) if self._fernet else value
        return raw.decode("utf-8")

    def add(self, role, content):
        with self._connect() as db:
            db.execute("INSERT INTO memories(role,content,created_at) VALUES(?,?,?)", (role, self._encode(content), datetime.now(timezone.utc).isoformat()))

    def recent(self, limit=12):
        with self._connect() as db:
            rows = db.execute("SELECT role,content FROM memories ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
        return [{"role": role, "content": self._decode(content)} for role, content in reversed(rows)]

    def search(self, query, limit=5):
        q = query.casefold().split()
        if not q:
            return []
        # Small local store: scan recent records; production RAG should use embeddings/vector DB.
        matches = []
        for item in self.recent(500):
            if item["role"] != "memory":
                continue
            if any(term in item["content"].casefold() for term in q):
                matches.append(item)
        return matches[-limit:]

    def export(self):
        return self.recent(100000)

    def backup(self, destination):
        """Create a consistent local SQLite backup at destination."""
        target = sqlite3.connect(str(destination))
        try:
            with self._connect() as source:
                source.backup(target)
        finally:
            target.close()
        return str(destination)

    def delete_all(self):
        with self._connect() as db:
            db.execute("DELETE FROM memories")
