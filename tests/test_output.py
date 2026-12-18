"""Tests for the output rendering module."""

from __future__ import annotations

import json

from ebay_research_assistant.output import to_json, to_markdown


def test_to_json():
    result = {
        "item": "Sony headphones",
        "price": {"suggested_price": 130.0, "currency": "USD"},
        "title": {"current_title": "Sony headphones", "suggested_title": "Sony headphones - Used"},
        "description": {"structure": ["a", "b"], "sample_opening": "test"},
        "condition": {"label": "pre-owned", "tips": ["tip1"]},
        "photos": {"tips": ["tip1"]},
        "shipping": {"tips": ["tip1"]},
        "demand": {"demand_level": "high", "demand_summary": "Good", "source": "fallback", "endpoint": "local"},
        "recommendation": "Price at $130.00",
    }
    text = to_json(result)
    parsed = json.loads(text)
    assert parsed["item"] == "Sony headphones"
    assert parsed["price"]["suggested_price"] == 130.0


def test_to_markdown_header():
    result = {
        "item": "Sony headphones",
        "price": {"suggested_price": 130.0, "currency": "USD"},
        "title": {"current_title": "Sony headphones", "suggested_title": "Sony headphones - Used", "tips": ["Tip1"]},
        "description": {"structure": ["a", "b"], "sample_opening": "opening text"},
        "condition": {"label": "pre-owned", "tips": ["tip1"]},
        "photos": {"tips": ["tip1"]},
        "shipping": {"tips": ["tip1"]},
        "demand": {"demand_level": "high", "demand_summary": "Strong demand", "source": "fallback", "endpoint": "local"},
        "recommendation": "Price at $130.00 (rising prices, 30 sales).",
    }
    md = to_markdown(result)
    assert "# eBay Listing Optimization: Sony headphones" in md
    assert "## 📊 Demand Analysis" in md
    assert "**Level:** High" in md
    assert "## 💰 Pricing" in md
    assert "## 📝 Title" in md
    assert "## 📄 Description" in md
    assert "## 🏷️ Condition" in md
    assert "## 🖼️ Photos" in md
    assert "## 📦 Shipping" in md
    assert "## 🎯 Overall Recommendation" in md


def test_to_markdown_contains_demand():
    result = {
        "item": "Sony headphones",
        "price": {"suggested_price": 130.0, "currency": "USD"},
        "title": {"current_title": "Sony headphones", "suggested_title": "Sony headphones - Used", "tips": []},
        "description": {"structure": [], "sample_opening": "test"},
        "condition": {"label": "pre-owned", "tips": []},
        "photos": {"tips": []},
        "shipping": {"tips": []},
        "demand": {"demand_level": "medium", "demand_summary": "Moderate demand", "source": "fallback", "endpoint": "local"},
        "recommendation": "Price at $130.00",
    }
    md = to_markdown(result)
    assert "Medium" in md or "medium" in md.lower()


def test_to_markdown_contains_recommendation():
    result = {
        "item": "Sony headphones",
        "price": {"suggested_price": 130.0, "currency": "USD"},
        "title": {"current_title": "Sony headphones", "suggested_title": "Sony headphones - Used", "tips": []},
        "description": {"structure": [], "sample_opening": "test"},
        "condition": {"label": "pre-owned", "tips": []},
        "photos": {"tips": []},
        "shipping": {"tips": []},
        "demand": {"demand_level": "high", "demand_summary": "Strong demand", "source": "fallback", "endpoint": "local"},
        "recommendation": "Price at $130.00",
    }
    md = to_markdown(result)
    assert "$130.00" in md
