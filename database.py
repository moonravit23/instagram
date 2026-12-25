from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterator

DB_PATH = Path(__file__).resolve().parent / "data" / "instagram.db"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
                views INTEGER NOT NULL CHECK (views >= 0),
                recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_snapshots_post_recorded
            ON snapshots(post_id, recorded_at);
            """
        )


def add_post(url: str, title: str = "") -> int:
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO posts (url, title) VALUES (?, ?)",
            (url.strip(), title.strip()),
        )
        return int(cursor.lastrowid)


def list_posts() -> list[sqlite3.Row]:
    with connect() as db:
        return db.execute(
            "SELECT id, url, title, created_at FROM posts ORDER BY id DESC"
        ).fetchall()


def add_snapshot(post_id: int, views: int) -> None:
    if views < 0:
        raise ValueError("조회수는 0 이상이어야 합니다.")

    with connect() as db:
        exists = db.execute(
            "SELECT 1 FROM posts WHERE id = ?", (post_id,)
        ).fetchone()
        if exists is None:
            raise ValueError("등록되지 않은 게시물입니다.")

        db.execute(
            "INSERT INTO snapshots (post_id, views) VALUES (?, ?)",
            (post_id, views),
        )


def get_snapshots(post_id: int) -> list[sqlite3.Row]:
    with connect() as db:
        return db.execute(
            """
            SELECT views, recorded_at
            FROM snapshots
            WHERE post_id = ?
            ORDER BY recorded_at ASC, id ASC
            """,
            (post_id,),
        ).fetchall()
