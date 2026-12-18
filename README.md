# eBay Research Assistant

A local-first Python CLI for eBay resellers to track price trends, analyze demand, and optimize listings — without API keys or paid subscriptions.

Built by **Asdale Dynamics, LLC** (Copyright © 2026 Asdale Dynamics, LLC).

## Features

- **Price trend tracking** — Import sold listings from CSV/JSON and view per-period price statistics (average, median, min, max, volume)
- **Demand analysis** — Connect to any OpenAI-compatible endpoint (default: local Ollama) for AI-powered demand assessment, with a fully offline fallback
- **Listing optimization** — Get actionable suggestions for pricing, titles, descriptions, condition, photos, and shipping
- **Markdown & JSON output** — Human-readable reports or machine-parseable data for automation
- **Zero API keys required** — Works entirely offline with local data and Ollama

## Who This Is For

Part-time eBay resellers and thrift flippers who:
- Can't afford Keepa/Terapeak subscriptions
- Spend hours manually researching sold listings
- Want data-driven pricing without cloud dependencies
- Prefer a local, privacy-respecting tool

## Installation

```bash
pip install -e .
```

Or run directly without installing:

```bash
python -m ebay_research_assistant.cli --help
```

## Quick Start

### 1. Export your sold listings from eBay

Go to eBay → Sold → Download/export your sold items as CSV or JSON. The tool expects columns like:
- `item_id` (or `itemId`)
- `title` (or `item_title`)
- `price` (or `sold_price`)
- `sold_date` (or `date`, `ended_date`)
- `condition` (optional)
- `category` (optional)
- `url` (optional)

### 2. Import into the local store

```bash
ebay-research import sold.csv --db my_research.db
```

```bash
ebay-research import sold.json --db my_research.db
```

Output:
```
Imported 42 sold listings into my_research.db
```

### 3. View price trends

```bash
ebay-research trend "Sony WH-1000XM4" --db my_research.db --period month
```

Output:
```
period_start | period_end | sales | min | max | avg | median | currency
--------------------------------------------------------------------------
2026-01-01   | 2026-01-31 | 5     | 120.0 | 135.0 | 127.5 | 127.5 | USD
2026-02-01   | 2026-02-28 | 3     | 110.0 | 145.0 | 127.5 | 127.5 | USD
2026-03-01   | 2026-03-31 | 2     | 150.0 | 155.0 | 152.5 | 152.5 | USD
```

### 4. Analyze demand (with Ollama or any OpenAI-compatible endpoint)

```bash
ebay-research demand "Sony WH-1000XM4" --db my_research.db --endpoint http://localhost:11434/api/chat --model llama3.2
```

If Ollama isn't running, the tool falls back to a local rule-based analysis:
```
# Demand Analysis: Sony WH-1000XM4
Source: fallback
Endpoint: http://localhost:11434/api/chat

## Demand level
high

## Summary
Strong demand: 10 sales across periods with a stable price trend. List now with confidence and price near the recent average.

## Trend
Direction: stable
Change: 0.0%
Average price: 127.5
Total sales: 10
```

### 5. Get full listing optimization (Markdown)

```bash
ebay-research optimize "Sony WH-1000XM4" --db my_research.db --format markdown
```

Output (truncated):
```
# eBay Listing Optimization: Sony WH-1000XM4

## 📊 Demand Analysis
**Level:** high
**Summary:** Strong demand: 10 sales across periods with a stable price trend...

## 💰 Pricing
- Recent average price: $127.50 (USD)
- **Suggested listing price:** $127.50
- Reason: Prices are stable - list at the recent average.

## 📝 Title
- Current title: Sony WH-1000XM4
- Suggested title: Sony WH-1000XM4 - Tested, pre-owned Condition, Fast Shipping
- Tips:
  - Lead with brand + model + key spec (size, color, generation).
  - Include condition words buyers search (e.g. 'like new', 'NWT').

...and more sections for Description, Condition, Photos, Shipping...
```

### 6. Get JSON output for automation

```bash
ebay-research optimize "Sony WH-1000XM4" --db my_research.db --format json --output report.json
```

```bash
cat report.json | jq '.price.suggested_price'
```

### 7. One-command report (trend + demand + optimization)

```bash
ebay-research report "Sony WH-1000XM4" --db my_research.db --format markdown
```

## Configuration

| Option | Default | Description |
|--------|---------|-------------|
| `--db` | `ebay_research.db` | SQLite database file |
| `--period` | `month` | Aggregation period: `day`, `week`, `month`, `year` |
| `--endpoint` | `http://localhost:11434/api/chat` | OpenAI-compatible chat endpoint |
| `--model` | `llama3.2` | Model name for the endpoint |
| `--format` | `markdown` | Output format: `markdown`, `json`, `text` |
| `--output` | stdout | Write output to file instead of stdout |

## Running with Ollama (Recommended)

```bash
# Install Ollama: https://ollama.com/
ollama pull llama3.2
ollama serve

# Then run eBay Research Assistant
ebay-research demand "Item Name" --db my.db
```

The tool works with **any** OpenAI-compatible endpoint — just change `--endpoint` and `--model`.

## Data Format

The CLI expects CSV/JSON with these fields (case-insensitive):

**CSV headers:**
```csv
item_id,title,price,sold_date,condition,category,url
```

**JSON structure:**
```json
{
  "listings": [
    {
      "item_id": "12345",
      "title": "Sony WH-1000XM4",
      "price": "120.00",
      "sold_date": "2026-01-15",
      "condition": "Used",
      "category": "Electronics",
      "url": "https://ebay.com/itm/12345"
    }
  ]
}
```

## Commands Reference

| Command | Description |
|---------|-------------|
| `import` | Import sold listings from CSV/JSON |
| `trend` | Show price trend table |
| `demand` | AI demand analysis |
| `optimize` | Full listing optimization report |
| `report` | Alias for `optimize` |

## License

MIT License — see [LICENSE](LICENSE) for details.

Copyright (c) 2026 Asdale Dynamics, LLC