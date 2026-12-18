"""Demand analysis through a configurable OpenAI-compatible endpoint.

Default endpoint is Ollama (http://localhost:11434/api/chat) so no API key
and no cloud account are required. If the endpoint cannot be reached, a
local rule-based fallback keeps the tool usable fully offline.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Optional

from .trends import trend_summary


class DemandAnalyzer:
    """Analyze eBay demand using an OpenAI-compatible chat endpoint."""

    DEFAULT_ENDPOINT = "http://localhost:11434/api/chat"
    DEFAULT_MODEL = "llama3.2"

    def __init__(
        self,
        endpoint: Optional[str] = None,
        model: Optional[str] = None,
        timeout: float = 10.0,
    ) -> None:
        self.endpoint = endpoint or self.DEFAULT_ENDPOINT
        self.model = model or self.DEFAULT_MODEL
        self.timeout = timeout

    # ------------------------------------------------------------------
    # Prompt building
    # ------------------------------------------------------------------
    @staticmethod
    def _build_prompt(item_title: str, rows: list[dict], summary: dict) -> str:
        lines = [
            f"Item: {item_title}",
            f"Sold listings analyzed: {summary['total_sales']} across {summary['periods']} periods.",
            f"Average price: {summary.get('avg_price')} USD.",
            f"Price trend: {summary['direction']} ({summary.get('change_pct')}% over the periods).",
            "Period detail (start, sales, min, max, avg, median):",
        ]
        for row in rows[-6:]:
            lines.append(
                f"  - {row['period_start']}: {row['count']} sales, "
                f"${row['min_price']}-${row['max_price']}, "
                f"avg ${row['avg_price']}, median ${row['median_price']}"
            )
        lines.append(
            "Task: Based only on this sold-listing history, rate buyer demand as "
            "high, medium, or low and explain in 2-3 short sentences what a reseller "
            "should expect. Keep it plain and practical."
        )
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Endpoint calls
    # ------------------------------------------------------------------
    def _call_endpoint(self, prompt: str) -> Optional[str]:
        is_ollama = "/api/chat" in self.endpoint
        if is_ollama:
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            }
        else:
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8")
        except (urllib.error.URLError, OSError, ValueError):
            return None

        try:
            parsed = json.loads(body)
        except ValueError:
            return None

        if is_ollama:
            message = parsed.get("message") or {}
            return message.get("content") or None
        choices = parsed.get("choices") or []
        if choices:
            message = choices[0].get("message") or {}
            return message.get("content") or None
        return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def analyze(self, item_title: str, rows: list[dict]) -> dict:
        summary = trend_summary(rows)
        prompt = self._build_prompt(item_title, rows, summary)
        llm_text = self._call_endpoint(prompt)

        if llm_text:
            source = "ollama" if "/api/chat" in self.endpoint else "endpoint"
            return {
                "item": item_title,
                "demand_level": self._demand_level(llm_text),
                "demand_summary": llm_text.strip(),
                "trend": summary,
                "source": source,
                "endpoint": self.endpoint,
            }

        # Local fallback - no network, no API key needed.
        direction = summary["direction"]
        sales = summary["total_sales"]
        if sales == 0:
            level = "unknown"
            text = "No sold listings found for this item. Demand cannot be assessed yet."
        elif len(rows) >= 2 and direction == "falling":
            level = "low"
            text = (
                f"Weakening demand: prices are trending down over {summary['periods']} periods. "
                "Price competitively or wait for the market to firm up."
            )
        elif sales >= 30:
            level = "high"
            text = (
                f"Strong demand: {sales} sales across periods with a {direction} price trend. "
                "List now with confidence and price near the recent average."
            )
        elif sales >= 5 and sales < 20:
            level = "medium"
            text = (
                f"Moderate demand: {sales} sales with a {direction} price trend. "
                "List at the median price and expect a normal time to sell."
            )
        elif sales >= 20 and sales < 30:
            level = "low"
            text = (
                f"Limited sales activity ({sales} total). Demand appears soft. "
                "Start with a lower, competitive price."
            )
        else:
            level = "low"
            text = (
                f"Limited sales activity ({sales} total). Demand appears soft. "
                "Start with a lower, competitive price."
            )
        return {
            "item": item_title,
            "demand_level": level,
            "demand_summary": text,
            "trend": summary,
            "source": "fallback",
            "endpoint": self.endpoint,
        }

    @staticmethod
    def _demand_level(text: str) -> str:
        lowered = text.lower()
        if "high" in lowered and "low" not in lowered:
            return "high"
        if "low" in lowered:
            return "low"
        return "medium"
