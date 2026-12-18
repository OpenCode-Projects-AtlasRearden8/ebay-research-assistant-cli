# STATUS - eBay Research Assistant

## What Was Built

A local-first Python CLI for eBay resellers that tracks price trends, analyzes
demand through a configurable OpenAI-compatible endpoint (default Ollama), and
produces Markdown/JSON listing optimization suggestions. No API keys required.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI tools, plain English,
step by step, never condescending.

## Project Files

| File | Purpose |
|------|---------|
| `idea.md` | Project idea with concrete problem, target audience, alternatives, verdict (VERDICT: BUILD) |
| `pyproject.toml` | Project metadata, console_scripts entry point (`ebay-research`) |
| `README.md` | Beginner-friendly documentation with Usage section and copy-paste commands |
| `LICENSE` | MIT License, Copyright (c) 2026 Asdale Dynamics, LLC |
| `STATUS.md` | This file |
| `ebay_research_assistant/__init__.py` | Package init |
| `ebay_research_assistant/cli.py` | argparse CLI with 5 subcommands (import, trend, demand, optimize, report) |
| `ebay_research_assistant/store.py` | SQLite-backed sold-listing store (CSV/JSON import) |
| `ebay_research_assistant/trends.py` | Price trend computation |
| `ebay_research_assistant/demand.py` | Demand analysis via Ollama/OpenAI endpoint with offline fallback |
| `ebay_research_assistant/optimize.py` | Listing optimization suggestions |
| `ebay_research_assistant/output.py` | Markdown/JSON rendering |
| `tests/test_*.py` | 43 pytest tests (all passing offline) |
| `tests/conftest.py` | Shared pytest fixtures |

## How to Run It

### Install

```bash
pip install -e .
```

### Workflow

```bash
# 1. Export sold listings from eBay as sold.csv or sold.json

# 2. Import into local SQLite store
ebay-research import sold.csv --db research.db

# 3. View price trends
ebay-research trend "Sony WH-1000XM4" --db research.db --period month

# 4. Analyze demand (Ollama default; falls back offline)
ebay-research demand "Sony WH-1000XM4" --db research.db

# 5. Full listing optimization (Markdown)
ebay-research optimize "Sony WH-1000XM4" --db research.db --format markdown

# 6. Save JSON report
ebay-research optimize "Sony WH-1000XM4" --db research.db --format json --output report.json
```

## Verification Results

- **pytest**: All 43 tests pass offline (`python3 -m pytest tests/`, 0 warnings)
- **CLI**: Installed via `pip install -e .`, `ebay-research --help` works
- **Import/Trend/Optimize/Demand/Report commands**: Verified end-to-end with sample CSV data
- **Markdown output**: Correct sections, headers, emoji, and content
- **JSON output**: Valid JSON, parseable
- **Offline fallback**: Works without Ollama running (rule-based demand analysis)
- **No API keys**: No keys or secrets anywhere in the codebase
- **No .github/workflows**: None created
- **LICENSE**: Copyright line exactly matches `Copyright (c) 2026 Asdale Dynamics, LLC`
- **README**: Credits Asdale Dynamics, LLC; beginner-friendly tone matching Dylan Asdale's style
- **Build**: `pip install -e .` succeeds cleanly

## Known Gaps

- eBay listing data must be exported manually from eBay (no direct eBay API integration — intentional, keeps the tool API-key-free)
- Only local Ollama or any OpenAI-compatible endpoint supported (no OpenAI, Anthropic, etc. without config change)
- Single SQLite file per database (no multi-user/server mode)
- Price buckets grouped by $25 intervals (non-configurable)
- No web GUI — CLI only

## Commit

- Initial commit on `main` (root-commit `6278459`), followed by this commit
- Plain commit messages, no Co-authored-by trailers
- Never pushed, no remote repos created