"""Tests for the trends module."""

from __future__ import annotations

from ebay_research_assistant.trends import (
    price_buckets,
    trend_rows,
    trend_summary,
)
from tests.conftest import SAMPLE_ROWS, store


def test_price_buckets(store: Store) -> None:
    rows = store.query()
    buckets = price_buckets(rows)
    assert len(buckets) > 0
    for b in buckets:
        assert b["max_price"] >= b["min_price"]
        assert b["count"] >= 1


def test_price_buckets_filtered(store: Store) -> None:
    rows = store.query(where="title LIKE ?", params=("%Nikon FE2%",))
    buckets = price_buckets(rows)
    assert len(buckets) > 0
    assert any(b["min_price"] <= 210 <= b["max_price"] for b in buckets)


def test_trend_rows(store: Store) -> None:
    rows = trend_rows(store, period="month")
    assert len(rows) > 0
    first = rows[0]
    for key in ("period_start", "period_end", "count", "min_price", "max_price",
                "avg_price", "median_price", "currency"):
        assert key in first


def test_trend_rows_no_query(store: Store) -> None:
    rows = trend_rows(store)
    assert len(rows) > 0


def test_trend_summary(store: Store) -> None:
    rows = trend_rows(store, period="month")
    summary = trend_summary(rows)
    assert summary["direction"] in {"rising", "falling", "stable", "unknown"}
    assert isinstance(summary["change_pct"], (int, float))
    assert summary["total_sales"] > 0
    assert summary["periods"] > 0


def test_trend_summary_empty() -> None:
    summary = trend_summary([])
    assert summary["direction"] == "unknown"
    assert summary["total_sales"] == 0
    assert summary["periods"] == 0
