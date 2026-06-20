from __future__ import annotations

import sqlite3
from pathlib import Path


class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    storage_path TEXT NOT NULL,
                    category TEXT NOT NULL,
                    chunk_count INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    category TEXT NOT NULL,
                    fallback INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def create_document(
        self,
        filename: str,
        storage_path: str,
        category: str,
        chunk_count: int,
    ) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO documents (filename, storage_path, category, chunk_count)
                VALUES (?, ?, ?, ?)
                """,
                (filename, storage_path, category, chunk_count),
            )
            return int(cursor.lastrowid)

    def list_documents(self) -> list[sqlite3.Row]:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                SELECT id, filename, category, chunk_count, created_at
                FROM documents
                ORDER BY created_at DESC, id DESC
                """
            )
            return cursor.fetchall()

    def log_chat(self, question: str, answer: str, category: str, fallback: bool) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO chat_history (question, answer, category, fallback)
                VALUES (?, ?, ?, ?)
                """,
                (question, answer, category, 1 if fallback else 0),
            )
