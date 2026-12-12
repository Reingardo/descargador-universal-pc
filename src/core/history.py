"""SQLite download history manager."""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from src.models import HistoryEntry


class HistoryManager:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_url TEXT NOT NULL,
                    title TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    media_type TEXT NOT NULL,
                    output_path TEXT NOT NULL,
                    item_count INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def add_entry(
        self,
        original_url: str,
        title: str,
        platform: str,
        media_type: str,
        output_path: str,
        item_count: int = 1,
    ) -> int:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO history (original_url, title, platform, media_type, output_path, item_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (original_url, title, platform, media_type, output_path, item_count, now),
            )
            conn.commit()
            return int(cur.lastrowid or 0)

    def list_entries(self, search: str = "", platform_filter: str = "") -> list[HistoryEntry]:
        query = "SELECT id, original_url, title, platform, media_type, output_path, item_count, created_at FROM history"
        clauses: list[str] = []
        params: list[str] = []
        if search.strip():
            clauses.append("(title LIKE ? OR original_url LIKE ? OR platform LIKE ?)")
            like = f"%{search.strip()}%"
            params.extend([like, like, like])
        if platform_filter and platform_filter != "Todas":
            clauses.append("platform = ?")
            params.append(platform_filter)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY id DESC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [
            HistoryEntry(
                id=r[0],
                original_url=r[1],
                title=r[2],
                platform=r[3],
                media_type=r[4],
                output_path=r[5],
                item_count=r[6],
                created_at=r[7],
            )
            for r in rows
        ]

    def delete_entry(self, entry_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM history WHERE id = ?", (entry_id,))
            conn.commit()

    def clear_all(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM history")
            conn.commit()
