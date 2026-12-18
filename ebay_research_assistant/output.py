"""Output rendering: Markdown and JSON for optimization results."""

from __future__ import annotations

import json
from typing import Any


def to_markdown(result: dict) -> str:
    lines: list[str] = []
    r = result
    item = r.get("item", "Listing")
    price = r.get("price", {})
    title = r.get("title", {})
    desc = r.get("description", {})
    cond = r.get("condition", {})
    photos = r.get("photos", {})
    ship = r.get("shipping", {})
    demand = r.get("demand", {})
    price_str = _p(price)
    title_cur = title.get("current_title", "")
    title_sug = title.get("suggested_title", "")
    level = demand.get("demand_level", "unknown")
    demand_text = demand.get("demand_summary", "No data available")
    rec = r.get("recommendation", "")

    lines.append(f"# eBay Listing Optimization: {item}")
    lines.append("")
    lines.append("## 📊 Demand Analysis")
    lines.append(f"**Level:** {level.capitalize()}")
    lines.append(f"**Summary:** {demand_text}")
    lines.append("")
    lines.append("## 💰 Pricing")
    lines.append(f"- Recent average price: {price_str}")
    if price.get("suggested_price") is not None:
        lines.append(f"- **Suggested listing price:** {_p_price(price['suggested_price'], price.get('currency', 'USD'))}")
    lines.append(f"- Reason: {price.get('reason', 'N/A')}")
    lines.append("")
    lines.append("## 📝 Title")
    lines.append(f"- Current title: {title_cur}")
    lines.append(f"- Suggested title: {title_sug}")
    lines.append(f"- Tips:")
    for tip in title.get("tips", []):
        lines.append(f"  - {tip}")
    lines.append("")
    lines.append("## 📄 Description")
    lines.append("- Recommended structure:")
    for line_text in desc.get("structure", []):
        lines.append(f"  {line_text}")
    lines.append("")
    lines.append(f"- Sample opening: \"{desc.get('sample_opening', '')}\"")
    lines.append("")
    lines.append("## 🏷️ Condition")
    lines.append(f"- Label: {cond.get('label', 'N/A')}")
    lines.append(f"- Tips:")
    for tip in cond.get("tips", []):
        lines.append(f"  - {tip}")
    lines.append("")
    lines.append("## 🖼️ Photos")
    lines.append(f"- Tips:")
    for tip in photos.get("tips", []):
        lines.append(f"  - {tip}")
    lines.append("")
    lines.append("## 📦 Shipping")
    lines.append(f"- Tips:")
    for tip in ship.get("tips", []):
        lines.append(f"  - {tip}")
    lines.append("")
    lines.append("## 🎯 Overall Recommendation")
    lines.append(f"> {rec}")

    return "\n".join(lines)


def to_json(result: dict) -> str:
    return json.dumps(result, indent=2, ensure_ascii=False)


def _p(price: dict) -> str:
    p = price.get("suggested_price")
    c = price.get("currency", "USD")
    return f"${p:.2f} ({c})" if p is not None else "No data"


def _p_price(value: float, currency: str) -> str:
    symbol = {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"}.get(currency, "$")
    return f"{symbol}{value:.2f}"
