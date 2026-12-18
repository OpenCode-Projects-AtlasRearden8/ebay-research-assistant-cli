"""Command-line interface for the eBay Research Assistant.

Subcommands:
    import   - import sold listings from a CSV/JSON file into the local store
    trend    - show price trend rows for an item
    demand   - analyze demand via a configurable OpenAI-compatible endpoint
    optimize - listing optimization suggestions (Markdown or JSON output)
    report   - full trend + demand + optimization report

No API keys are required; the default LLM endpoint is a local Ollama instance.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from .demand import DemandAnalyzer
from .optimize import optimize
from .output import to_json, to_markdown
from .store import Store
from .trends import price_buckets, trend_rows


def _store_from_args(args: argparse.Namespace) -> Store:
    return Store(args.db)


def _emit(args: argparse.Namespace, text: str) -> None:
    output = getattr(args, "output", None)
    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(text)
            if not text.endswith("\n"):
                fh.write("\n")
        print(f"Wrote {output}")
    else:
        print(text)


def cmd_import(args: argparse.Namespace) -> int:
    store = _store_from_args(args)
    path = args.path
    count = 0
    try:
        if path.lower().endswith(".csv"):
            count = store.import_csv(path)
        elif path.lower().endswith(".json"):
            count = store.import_json(path)
        else:
            print("Unsupported file type: use .csv or .json", file=sys.stderr)
            return 2
    finally:
        store.close()
    print(f"Imported {count} sold listings into {store.path}", file=sys.stderr)
    return 0


def cmd_trend(args: argparse.Namespace) -> int:
    store = _store_from_args(args)
    try:
        rows = trend_rows(store, item_query=args.query or "", period=args.period)
        if args.format == "json":
            text = json.dumps(rows, indent=2, ensure_ascii=False)
        else:
            if not rows:
                text = "No sold listings found for this query."
            else:
                lines = ["period_start | period_end | sales | min | max | avg | median | currency"]
                lines.append("-" * 78)
                for row in rows:
                    lines.append(
                        f"{row['period_start']} | {row['period_end']} | {row['count']} | "
                        f"{row['min_price']} | {row['max_price']} | {row['avg_price']} | "
                        f"{row['median_price']} | {row['currency']}"
                    )
                text = "\n".join(lines)
        _emit(args, text)
        return 0
    finally:
        store.close()


def cmd_demand(args: argparse.Namespace) -> int:
    store = _store_from_args(args)
    try:
        rows = trend_rows(store, item_query=args.query or "", period=args.period)
        analyzer = DemandAnalyzer(endpoint=args.endpoint, model=args.model)
        result = analyzer.analyze(args.query or "item", rows)
        if args.format == "json":
            text = json.dumps(result, indent=2, ensure_ascii=False)
        else:
            lines = [
                f"# Demand Analysis: {result['item']}",
                f"Source: {result['source']}",
                f"Endpoint: {result['endpoint']}",
                "",
                "## Demand level",
                result["demand_level"],
                "",
                "## Summary",
                result["demand_summary"],
                "",
                "## Trend",
                f"Direction: {result['trend']['direction']}",
                f"Change: {result['trend']['change_pct']}%",
                f"Average price: {result['trend']['avg_price']}",
                f"Total sales: {result['trend']['total_sales']}",
            ]
            text = "\n".join(lines)
        _emit(args, text)
        return 0
    finally:
        store.close()


def cmd_optimize(args: argparse.Namespace) -> int:
    store = _store_from_args(args)
    try:
        rows = trend_rows(store, item_query=args.query or "", period=args.period)
        analyzer = DemandAnalyzer(endpoint=args.endpoint, model=args.model)
        result = optimize(
            args.query or "item",
            rows,
            analyzer=analyzer,
            endpoint=args.endpoint,
            model=args.model,
        )
        if args.format == "json":
            text = to_json(result)
        else:
            text = to_markdown(result)
        _emit(args, text)
        return 0
    finally:
        store.close()


def cmd_report(args: argparse.Namespace) -> int:
    """Alias for optimize - one command that reports trend, demand, and advice."""
    return cmd_optimize(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ebay-research",
        description="eBay Research Assistant - local price trends, demand analysis, "
        "and listing optimization for resellers.",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_import = sub.add_parser("import", help="Import sold listings from CSV or JSON")
    p_import.add_argument("path", help="Path to .csv or .json sold-listing file")
    p_import.add_argument("--db", default="ebay_research.db",
                          help="Path to the local SQLite store")
    p_import.set_defaults(func=cmd_import)

    p_trend = sub.add_parser("trend", help="Show price trend rows for an item")
    p_trend.add_argument("query", nargs="?", help="Item title keyword to filter by")
    p_trend.add_argument("--db", default="ebay_research.db",
                          help="Path to the local SQLite store")
    p_trend.add_argument("--period", choices=["day", "week", "month", "year"], default="month")
    p_trend.add_argument("--format", choices=["text", "json"], default="text")
    p_trend.set_defaults(func=cmd_trend)

    p_demand = sub.add_parser("demand", help="Analyze demand via an OpenAI-compatible endpoint")
    p_demand.add_argument("query", nargs="?", help="Item title keyword to filter by")
    p_demand.add_argument("--db", default="ebay_research.db",
                          help="Path to the local SQLite store")
    p_demand.add_argument("--period", choices=["day", "week", "month", "year"], default="month")
    p_demand.add_argument("--endpoint", default=None, help="LLM endpoint URL (default: local Ollama)")
    p_demand.add_argument("--model", default=None, help="Model name (default: llama3.2)")
    p_demand.add_argument("--format", choices=["text", "json"], default="text")
    p_demand.add_argument("--output", default=None, help="Write output to this file instead of stdout")
    p_demand.set_defaults(func=cmd_demand)

    p_opt = sub.add_parser("optimize", help="Listing optimization suggestions")
    p_opt.add_argument("query", nargs="?", help="Item title keyword to filter by")
    p_opt.add_argument("--db", default="ebay_research.db",
                          help="Path to the local SQLite store")
    p_opt.add_argument("--period", choices=["day", "week", "month", "year"], default="month")
    p_opt.add_argument("--endpoint", default=None, help="LLM endpoint URL (default: local Ollama)")
    p_opt.add_argument("--model", default=None, help="Model name (default: llama3.2)")
    p_opt.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_opt.add_argument("--output", default=None, help="Write output to this file instead of stdout")
    p_opt.set_defaults(func=cmd_optimize)

    p_report = sub.add_parser("report", help="Full trend + demand + optimization report")
    p_report.add_argument("query", nargs="?", help="Item title keyword to filter by")
    p_report.add_argument("--db", default="ebay_research.db",
                          help="Path to the local SQLite store")
    p_report.add_argument("--period", choices=["day", "week", "month", "year"], default="month")
    p_report.add_argument("--endpoint", default=None, help="LLM endpoint URL (default: local Ollama)")
    p_report.add_argument("--model", default=None, help="Model name (default: llama3.2)")
    p_report.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_report.add_argument("--output", default=None, help="Write output to this file instead of stdout")
    p_report.set_defaults(func=cmd_report)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
