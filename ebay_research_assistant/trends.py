"""Price trend computation for eBay sold listings.

All calculations run on local data already imported into the Store.
No network access is required.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from statistics import mean, median
from typing import Optional

from .store import Store


def _period_bounds(period: str, anchor: date) -> tuple[date, date]:
    """Return (start, end) dates for the period containing `anchor`."""
    if period == "day":
        return anchor, anchor
    if period == "week":
        start = anchor - timedelta(days=anchor.weekday())
        return start, start + timedelta(days=6)
    if period == "month":
        start = anchor.replace(day=1)
        if start.month == 12:
            end = start.replace(year=start.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end = start.replace(month=start.month + 1, day=1) - timedelta(days=1)
        return start, end
    if period == "year":
        return anchor.replace(month=1, day=1), anchor.replace(month=12, day=31)
    raise ValueError(f"Unknown period: {period}")


def trend_rows(store: Store, item_query: str = "", period: str = "month") -> list[dict]:
    """Aggregate sold listings into per-period price stats.

    Args:
        store: Store holding imported sold listings.
        item_query: Optional substring matched against titles (case-insensitive).
        period: 'day', 'week', 'month', or 'year'.

    Returns a list of dicts, one per period with sales:
        period_start, period_end, count, min_price, max_price,
        avg_price, median_price, currency
    """
    rows = store.query(where="title LIKE ?", params=(f"%{item_query}%",)) if item_query else store.query()

    buckets: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        sold = date.fromisoformat(row["sold_date"])
        start, _ = _period_bounds(period, sold)
        buckets[start.isoformat()].append(row)

    result: list[dict] = []
    for start_iso in sorted(buckets):
        group = buckets[start_iso]
        prices = [r["price"] for r in group]
        currency = group[0]["currency"] or "USD"
        start_date = date.fromisoformat(start_iso)
        _, end_date = _period_bounds(period, start_date)
        result.append(
            {
                "period_start": start_iso,
                "period_end": end_date.isoformat(),
                "count": len(group),
                "min_price": round(min(prices), 2),
                "max_price": round(max(prices), 2),
                "avg_price": round(mean(prices), 2),
                "median_price": round(median(prices), 2),
                "currency": currency,
            }
        )
    return result


def trend_summary(rows: list[dict]) -> dict:
    """Summarize overall direction from per-period rows."""
    if not rows:
        return {
            "direction": "unknown",
            "change_pct": None,
            "avg_price": None,
            "total_sales": 0,
            "periods": 0,
        }
    first_avg = rows[0]["avg_price"]
    last_avg = rows[-1]["avg_price"]
    change_pct = round(((last_avg - first_avg) / first_avg) * 100, 1) if first_avg else 0.0
    if change_pct > 5:
        direction = "rising"
    elif change_pct < -5:
        direction = "falling"
    else:
        direction = "stable"
    return {
        "direction": direction,
        "change_pct": change_pct,
        "avg_price": round(mean([r["avg_price"] for r in rows]), 2),
        "total_sales": sum(r["count"] for r in rows),
        "periods": len(rows),
    }


def price_buckets(rows: list[dict]) -> list[dict]:
    """Group sold prices into $25 buckets to show where demand clusters.

    Args:
        rows: Per-period trend rows (as returned by trend_rows).
    """
    counts: dict[int, int] = defaultdict(int)
    for row in rows:
        bucket = int(row["price"] // 25) * 25
        counts[bucket] += 1
    return [
        {"min_price": b, "max_price": b + 24, "count": c}
        for b, c in sorted(counts.items())
    ]
