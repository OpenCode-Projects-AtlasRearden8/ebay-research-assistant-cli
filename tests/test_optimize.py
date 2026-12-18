"""Tests for the listing optimization module."""

from __future__ import annotations

import pytest

from ebay_research_assistant.demand import DemandAnalyzer
from ebay_research_assistant.optimize import optimize


def _rows():
    return [
        {
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "count": 30,
            "min_price": 100.0,
            "max_price": 160.0,
            "avg_price": 130.0,
            "median_price": 130.0,
            "currency": "USD",
        }
    ]


def test_optimize_returns_expected_sections():
    result = optimize("Sony WH-1000XM4 headphones", _rows())
    for key in ("item", "price", "title", "description", "condition",
                "photos", "shipping", "demand", "recommendation"):
        assert key in result


def test_optimize_price_suggestion():
    result = optimize("Sony WH-1000XM4 headphones", _rows())
    price = result["price"]
    assert price["suggested_price"] is not None


def test_optimize_no_history_price_none():
    result = optimize("Unknown item", [])
    assert result["price"]["suggested_price"] is None


def test_optimize_title_has_content():
    result = optimize("Sony WH-1000XM4 headphones", _rows())
    assert result["title"]["suggested_title"]
    assert len(result["title"]["tips"]) >= 2


def test_optimize_description_structure():
    result = optimize("Sony WH-1000XM4 headphones", _rows())
    desc = result["description"]
    assert len(desc["structure"]) >= 3
    assert desc["sample_opening"]


def test_optimize_includes_demand():
    result = optimize("Sony WH-1000XM4 headphones", _rows())
    demand = result["demand"]
    assert demand["demand_level"] in {"high", "medium", "low", "unknown"}
    assert demand["source"] == "fallback"


def test_optimize_recommendation_nonempty():
    result = optimize("Sony WH-1000XM4 headphones", _rows())
    assert result["recommendation"]
    assert "$" in result["recommendation"]


def test_optimize_passed_analyzer_used():
    analyzer = DemandAnalyzer()
    result = optimize("Sony WH-1000XM4 headphones", _rows(), analyzer=analyzer)
    assert result["demand"]["source"] == "fallback"
