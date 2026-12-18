"""Listing optimization suggestions derived from local trend data.

Rule-based, beginner-friendly advice for eBay resellers: title keywords,
price positioning, description structure, condition notes, and shipping.
Works fully offline; an LLM endpoint can optionally polish the output.
"""

from __future__ import annotations

from typing import Optional

from .demand import DemandAnalyzer
from .trends import trend_summary


def _money(value: Optional[float], currency: str = "USD") -> str:
    symbol = {"USD": "$", "EUR": "\u20ac", "GBP": "\u00a3", "JPY": "\u00a5"}.get(currency, "$")
    if value is None:
        return f"{symbol}--"
    return f"{symbol}{value:,.2f}"


def optimize(
    item_title: str,
    rows: list[dict],
    analyzer: Optional[DemandAnalyzer] = None,
    endpoint: Optional[str] = None,
    model: Optional[str] = None,
) -> dict:
    """Produce listing optimization suggestions for an item.

    Args:
        item_title: The item being listed (used to filter trend data).
        rows: Per-period trend rows for the item.
        analyzer: Optional pre-built DemandAnalyzer.
        endpoint: LLM endpoint to polish suggestions (Ollama by default).
        model: Model name for the endpoint.

    Returns a dict with sections: price, title, description, condition,
    photos, shipping, and an overall recommendation string.
    """
    summary = trend_summary(rows)
    direction = summary["direction"]
    avg_price = summary["avg_price"]

    # ---------- Price suggestion ----------
    if avg_price is None:
        price_section = {
            "suggested_price": None,
            "reason": "No sales history found - research comparable listings manually first.",
        }
    else:
        if direction == "rising":
            suggested = round(avg_price * 1.05, 2)
            reason = "Prices are rising - list slightly above the recent average."
        elif direction == "falling":
            suggested = round(avg_price * 0.95, 2)
            reason = "Prices are falling - price just under the recent average to sell faster."
        else:
            suggested = round(avg_price, 2)
            reason = "Prices are stable - list at the recent average."
        price_section = {
            "suggested_price": suggested,
            "currency": rows[0].get("currency", "USD") if rows else "USD",
            "reason": reason,
            "recent_avg": avg_price,
        }

    # ---------- Title suggestion ----------
    title_section = {
        "current_title": item_title,
        "suggested_title": _suggest_title(item_title),
        "tips": [
            "Lead with brand + model + key spec (size, color, generation).",
            "Include condition words buyers search (e.g. 'like new', 'NWT').",
            "Avoid ALL CAPS and excessive punctuation.",
        ],
    }

    # ---------- Description ----------
    desc_section = {
        "structure": [
            "1. One-sentence summary: what it is, brand, model, condition.",
            "2. Key specs and measurements (include units).",
            "3. What works / what's included (cables, box, manuals).",
            "4. Flaws or wear, shown in photos - honesty builds trust.",
            "5. Shipping and return policy in plain language.",
        ],
        "sample_opening": f"{item_title} in {_condition_label(summary)} condition. "
        "Tested and working unless noted above.",
    }

    # ---------- Condition ----------
    condition_section = {
        "label": _condition_label(summary),
        "tips": [
            "Use eBay's condition drop-down exactly - it affects search placement.",
            "Photos of flaws reduce returns and case claims.",
        ],
    }

    # ---------- Photos ----------
    photos_section = {
        "tips": [
            "8-12 photos: front, back, sides, top, bottom, ports, labels.",
            "One photo per flaw or wear mark.",
            "Use natural daylight, plain background, include scale reference.",
        ]
    }

    # ---------- Shipping ----------
    shipping_section = {
        "tips": [
            "Offer free shipping when possible - it boosts search placement.",
            "Weigh the packed item and calculate shipping before listing.",
            "Use a shipping label printer and eBay labels for tracking.",
        ]
    }

    # ---------- Demand analysis ----------
    if analyzer is None:
        analyzer = DemandAnalyzer(endpoint=endpoint, model=model)
    demand = analyzer.analyze(item_title, rows)

    recommendation = (
        f"Price at {_money(price_section['suggested_price'], price_section.get('currency', 'USD'))} "
        f"({price_section['reason'].lower()}) "
        f"Demand: {demand['demand_level']} - {demand['demand_summary']}"
    )

    return {
        "item": item_title,
        "price": price_section,
        "title": title_section,
        "description": desc_section,
        "condition": condition_section,
        "photos": photos_section,
        "shipping": shipping_section,
        "demand": demand,
        "recommendation": recommendation,
    }


def _suggest_title(title: str) -> str:
    words = [w for w in title.split() if w.isalnum() or "-" in w]
    core = " ".join(words[:6]) if words else title
    return f"{core} - Tested, {_condition_label({'total_sales': 0})} Condition, Fast Shipping"


def _condition_label(summary: dict) -> str:
    sales = summary.get("total_sales", 0) or 0
    if sales >= 20:
        return "pre-owned, strong aftermarket"
    if sales >= 5:
        return "pre-owned"
    return "pre-owned (limited sales data)"
