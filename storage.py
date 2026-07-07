"""
Simple SQLite-backed storage to remember which articles we've already
seen and analyzed, so we don't re-alert on the same news every run.
"""

import sqlite3
import hashlib
from contextlib import contextmanager


def _article_id(url: str, title: str) -> str:
    key = (url or title).strip().lower()
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


@contextmanager
def _connect(db_path: str):
    conn = sqlite3.connect(db_path)
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: str):
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS seen_articles (
                id TEXT PRIMARY KEY,
                title TEXT,
                url TEXT,
                published TEXT,
                seen_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def filter_new_articles(db_path: str, articles: list) -> list:
    """Given a list of article dicts (with 'title' and 'url'), return
    only the ones we haven't stored before."""
    new_articles = []
    with _connect(db_path) as conn:
        for art in articles:
            aid = _article_id(art.get("url", ""), art.get("title", ""))
            row = conn.execute(
                "SELECT 1 FROM seen_articles WHERE id = ?", (aid,)
            ).fetchone()
            if row is None:
                art["_id"] = aid
                new_articles.append(art)
    return new_articles


def mark_seen(db_path: str, articles: list):
    with _connect(db_path) as conn:
        for art in articles:
            aid = art.get("_id") or _article_id(art.get("url", ""), art.get("title", ""))
            conn.execute(
                "INSERT OR IGNORE INTO seen_articles (id, title, url, published) VALUES (?, ?, ?, ?)",
                (aid, art.get("title", ""), art.get("url", ""), art.get("published", "")),
            )
        conn.commit()
