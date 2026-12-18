"""Local SQLite store for eBay sold-listing data.

Keeps imported sold listings (from eBay's "sold" pages or exported CSVs)
on disk so trend and demand analysis can run fully offline.
"""

from __future__ import annotations

import csv
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional

DEFAULT_DB_NAME = "ebay_research.db"


def _parse_price(value: object) -> Optional[float]:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    for ch in "$£€, ¥":
        text = text.replace(ch, "")
    try:
        return float(text)
    except ValueError:
        return None


def _parse_date(value: object) -> Optional[str]:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    # Fall back to first 10 chars if they look like a date.
    return text[:10] if len(text) >= 10 else None


class Store:
    """SQLite-backed store of sold listings used for trend analysis."""

    def __init__(self, path: str | Path = DEFAULT_DB_NAME) -> None:
        self.path = Path(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS listings (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id         TEXT NOT NULL,
                title           TEXT NOT NULL,
                price           REAL NOT NULL,
                currency        TEXT NOT NULL DEFAULT 'USD',
                sold_date       TEXT NOT NULL,
                condition       TEXT,
                category        TEXT,
                url             TEXT,
                source_file     TEXT,
                imported_at     TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_listings_item_id
                ON listings(item_id);
            CREATE INDEX IF NOT EXISTS idx_listings_sold_date
                ON listings(sold_date);
            CREATE INDEX IF NOT EXISTS idx_listings_title
                ON listings(title);
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def import_rows(self, rows: Iterable[dict], source_file: Optional[str] = None) -> int:
        """Import sold-listing rows into the store. Returns count inserted."""
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        count = 0
        for row in rows:
            price = _parse_price(row.get("price") or row.get("sold_price"))
            if price is None:
                continue
            title = str(row.get("title") or row.get("item_title") or "").strip()
            if not title:
                continue
            item_id = str(row.get("item_id") or row.get("itemId") or row.get("url") or title)
            sold_date = _parse_date(row.get("sold_date") or row.get("date") or row.get("ended_date"))
            if sold_date is None:
                sold_date = datetime.utcnow().strftime("%Y-%m-%d")
            self.conn.execute(
                """
                INSERT INTO listings
                    (item_id, title, price, currency, sold_date, condition,
                     category, url, source_file, imported_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item_id,
                    title,
                    price,
                    str(row.get("currency") or "USD"),
                    sold_date,
                    str(row.get("condition") or ""),
                    str(row.get("category") or ""),
                    str(row.get("url") or ""),
                    source_file,
                    now,
                ),
            )
            count += 1
        self.conn.commit()
        return count

    def import_csv(self, path: str | Path) -> int:
        path = Path(path)
        with path.open(newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            return self.import_rows(reader, source_file=str(path))

    def import_json(self, path: str | Path) -> int:
        path = Path(path)
        with path.open(encoding="utf-8-sig") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            rows = data.get("listings") or data.get("items") or [data]
        elif isinstance(data, list):
            rows = data
        else:
            raise ValueError("Unsupported JSON shape: expected list or object with 'listings'")
        return self.import_rows(rows, source_file=str(path))

    def query(self, where: str = "", params: tuple = (), limit: Optional[int] = None) -> list[dict]:
        sql = "SELECT id, item_id, title, price, currency, sold_date, condition, category, url FROM listings"
        if where:
            sql += " WHERE " + where
        sql += " ORDER BY sold_date ASC, id ASC"
        if limit is not None:
            sql += f" LIMIT {int(limit)}"
        rows = self.conn.execute(sql, params).fetchall()
        columns = [
            "id", "item_id", "title", "price", "currency", "sold_date",
            "condition", "category", "url",
        ]
        return [dict(zip(columns, row)) for row in rows]

    def titles(self) -> list[str]:
        rows = self.conn.execute(
            "SELECT DISTINCT title FROM listings ORDER BY title"
        ).fetchall()
        return [row[0] for row in rows]
