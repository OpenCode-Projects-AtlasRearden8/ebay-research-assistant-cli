"""Tests for the Store module."""

from __future__ import annotations

from ebay_research_assistant.store import Store, _parse_date, _parse_price

from tests.conftest import SAMPLE_ROWS, store


def test_parse_price():
    assert _parse_price("$120.00") == 120.0
    assert _parse_price("120.00") == 120.0
    assert _parse_price(None) is None
    assert _parse_price("") is None
    assert _parse_price("£100") == 100.0
    assert _parse_price("€85.50") == 85.5


def test_parse_date():
    assert _parse_date("2026-01-05") == "2026-01-05"
    assert _parse_date("01/05/2026") == "2026-01-05"
    assert _parse_date(None) is None
    assert _parse_date("") is None


def test_store_init(store: Store) -> None:
    rows = store.query()
    assert len(rows) == len(SAMPLE_ROWS)


def test_store_csv_import(sample_csv, tmp_path) -> None:
    db = tmp_path / "store2.db"
    s = Store(str(db))
    count = s.import_csv(sample_csv)
    assert count == len(SAMPLE_ROWS)
    rows = s.query()
    assert len(rows) == len(SAMPLE_ROWS)
    s.close()


def test_store_json_import(sample_json, tmp_path) -> None:
    db = tmp_path / "store3.db"
    s = Store(str(db))
    count = s.import_json(sample_json)
    assert count == len(SAMPLE_ROWS)
    rows = s.query()
    assert len(rows) == len(SAMPLE_ROWS)
    s.close()


def test_store_query(store: Store) -> None:
    rows = store.query(where="title LIKE ?", params=("%Sony%",))
    assert len(rows) == 5  # 5 Sony rows out of 6


def test_store_titles(store: Store) -> None:
    titles = store.titles()
    assert any("Sony" in t for t in titles)
    assert any("Nikon" in t for t in titles)


def test_store_close(store: Store) -> None:
    store.close()


def test_store_price_buckets(store: Store) -> None:
    from ebay_research_assistant.trends import price_buckets
    rows = store.query()
    buckets = price_buckets(rows)
    assert len(buckets) > 0
    for b in buckets:
        assert b["max_price"] >= b["min_price"]
        assert b["count"] >= 1


def test_store_trend_rows(store: Store) -> None:
    from ebay_research_assistant.trends import trend_rows
    rows = trend_rows(store, period="month")
    assert len(rows) > 0
    first = rows[0]
    for key in ("period_start", "period_end", "count", "min_price", "max_price",
                "avg_price", "median_price", "currency"):
        assert key in first


def test_store_trend_summary(store: Store) -> None:
    from ebay_research_assistant.trends import trend_rows, trend_summary
    rows = trend_rows(store, period="month")
    summary = trend_summary(rows)
    assert summary["direction"] in {"rising", "falling", "stable", "unknown"}
    assert isinstance(summary["change_pct"], (int, float))
    assert summary["total_sales"] > 0
    assert summary["periods"] > 0


def test_store_trend_summary_no_data(tmp_path) -> None:
    db = tmp_path / "empty.db"
    s = Store(str(db))
    from ebay_research_assistant.trends import trend_rows, trend_summary
    rows = trend_rows(s, period="month")
    summary = trend_summary(rows)
    assert summary["direction"] == "unknown"
    assert summary["total_sales"] == 0
    assert summary["periods"] == 0
    s.close()
