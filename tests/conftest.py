"""Shared pytest fixtures for eBay Research Assistant tests."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from ebay_research_assistant.store import Store

SAMPLE_ROWS = [
    {
        "item_id": "111",
        "title": "Sony WH-1000XM4 headphones",
        "price": 120.0,
        "currency": "USD",
        "sold_date": "2026-01-05",
        "condition": "Used",
        "category": "Electronics",
        "url": "https://example.com/111",
    },
    {
        "item_id": "112",
        "title": "Sony WH-1000XM4 headphones",
        "price": 135.0,
        "currency": "USD",
        "sold_date": "2026-01-12",
        "condition": "Used",
        "category": "Electronics",
        "url": "https://example.com/112",
    },
    {
        "item_id": "113",
        "title": "Sony WH-1000XM4 headphones",
        "price": 110.0,
        "currency": "USD",
        "sold_date": "2026-02-03",
        "condition": "Used",
        "category": "Electronics",
        "url": "https://example.com/113",
    },
    {
        "item_id": "114",
        "title": "Sony WH-1000XM4 headphones",
        "price": 145.0,
        "currency": "USD",
        "sold_date": "2026-02-10",
        "condition": "Used",
        "category": "Electronics",
        "url": "https://example.com/114",
    },
    {
        "item_id": "115",
        "title": "Sony WH-1000XM4 headphones",
        "price": 155.0,
        "currency": "USD",
        "sold_date": "2026-03-01",
        "condition": "Used",
        "category": "Electronics",
        "url": "https://example.com/115",
    },
    {
        "item_id": "222",
        "title": "Vintage Nikon FE2 film camera",
        "price": 210.0,
        "currency": "USD",
        "sold_date": "2026-01-20",
        "condition": "Good",
        "category": "Cameras",
        "url": "https://example.com/222",
    },
]


@pytest.fixture
def store(tmp_path: Path) -> Store:
    db = tmp_path / "test.db"
    s = Store(str(db))
    s.import_rows(SAMPLE_ROWS, source_file="sample.csv")
    return s


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    path = tmp_path / "sold.csv"
    lines = ["item_id,title,price,sold_date,condition,category,url"]
    for row in SAMPLE_ROWS:
        lines.append(
            f"{row['item_id']},{row['title']},{row['price']},"
            f"{row['sold_date']},{row['condition']},{row['category']},{row['url']}"
        )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


@pytest.fixture
def sample_json(tmp_path: Path) -> Path:
    path = tmp_path / "sold.json"
    path.write_text(json.dumps({"listings": SAMPLE_ROWS}), encoding="utf-8")
    return path
