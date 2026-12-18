"""Tests for the demand analysis module - fully offline, no network."""

from __future__ import annotations

import pytest

from ebay_research_assistant.demand import DemandAnalyzer
from ebay_research_assistant.trends import trend_summary


def test_demand_fallback_no_endpoint():
    """When no endpoint is reachable, analyzer falls back to rules."""
    analyzer = DemandAnalyzer(endpoint="http://localhost:9999/api/chat", model="llama3.2")
    rows = [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "count": 50,
            "min_price": 100.0,
            "max_price": 150.0,
            "avg_price": 125.0,
            "median_price": 125.0,
            "currency": "USD",
        }
    ]
    result = analyzer.analyze("Sony headphones", rows)
    assert result["source"] == "fallback"
    assert result["demand_level"] in {"high", "medium", "low"}
    assert isinstance(result["demand_summary"], str)


def test_demand_endpoint_unreachable():
    """Endpoint that can't be reached falls back gracefully."""
    analyzer = DemandAnalyzer(
        endpoint="http://127.0.0.1:11434/api/chat",
        model="llama3.2",
    )
    rows = [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "count": 50,
            "min_price": 100.0,
            "max_price": 150.0,
            "avg_price": 125.0,
            "median_price": 125.0,
            "currency": "USD",
        }
    ]
    result = analyzer.analyze("Sony headphones", rows)
    assert result["source"] == "fallback"
    assert result["demand_level"] in {"high", "medium", "low"}


def test_demand_with_trending_rows():
    """High sales volume = high demand in fallback."""
    analyzer = DemandAnalyzer()
    rows = [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "count": 45,
            "min_price": 100.0,
            "max_price": 140.0,
            "avg_price": 120.0,
            "median_price": 120.0,
            "currency": "USD",
        }
    ]
    result = analyzer.analyze("Sony headphones", rows)
    assert result["source"] == "fallback"
    assert result["demand_level"] == "high"


def test_demand_stable_rows_medium():
    """Moderate sales = medium demand in fallback."""
    analyzer = DemandAnalyzer()
    rows = [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "count": 12,
            "min_price": 100.0,
            "max_price": 120.0,
            "avg_price": 110.0,
            "median_price": 110.0,
            "currency": "USD",
        }
    ]
    result = analyzer.analyze("Sony headphones", rows)
    assert result["source"] == "fallback"
    assert result["demand_level"] == "medium"


def test_demand_no_sales_unknown():
    """Zero sales → unknown demand."""
    analyzer = DemandAnalyzer()
    rows = []
    result = analyzer.analyze("Sony headphones", rows)
    assert result["source"] == "fallback"
    assert result["demand_level"] == "unknown"


def test_demand_falling_prices_low():
    """Falling prices → low demand regardless of volume."""
    analyzer = DemandAnalyzer()
    rows = [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "count": 25,
            "min_price": 50.0,
            "max_price": 100.0,
            "avg_price": 75.0,
            "median_price": 75.0,
            "currency": "USD",
        }
    ]
    result = analyzer.analyze("Sony headphones", rows)
    assert result["source"] == "fallback"
    assert result["demand_level"] == "low"


def test_demand_llm_prompt_contains_key_info():
    """When endpoint returns text, prompt should contain analysis data."""
    analyzer = DemandAnalyzer(endpoint="http://localhost:9999/api/chat", model="test")
    rows = [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-03-31",
            "count": 60,
            "min_price": 80.0,
            "max_price": 200.0,
            "avg_price": 140.0,
            "median_price": 130.0,
            "currency": "USD",
        }
    ]
    summary = trend_summary(rows)
    prompt = analyzer._build_prompt("Sony headphones", rows, summary)
    assert "Sony headphones" in prompt
    assert "60" in prompt  # total sales count
    assert "140" in prompt  # avg price
    assert "demand" in prompt.lower()
