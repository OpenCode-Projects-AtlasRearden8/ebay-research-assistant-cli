# eBay Research Assistant

A friendly, local-first Python CLI that helps eBay resellers track price trends,
analyze demand, and get listing optimization suggestions — without API keys or
paid subscriptions like Keepa or Terapeak.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI tools, plain English,
step by step, never condescending.
Copyright © 2026 Asdale Dynamics, LLC.

---

## What this does

If you sell on eBay, you probably know the drill: you find something at a
thrift store or garage sale, and you wonder — is this actually selling? What
should I list it for? Is demand going up or down?

Right now you might cope by keeping spreadsheets, opening eBay sold listings one
at a time, or just guessing at market timing. That works, but it takes hours
and it's easy to second-guess yourself.

This tool does three things:

1. **Tracks price trends** — Import your sold listings and see what items sold
   for, month by month (average price, median, min, max, and how many sold).
2. **Analyzes demand** — Ask a local AI (Ollama by default) whether demand is
   high, medium, or low for an item, based on your own sold-listing history.
   No internet needed if Ollama isn't available — it falls back to simple
   rules that still work offline.
3. **Suggests listing optimizations** — Get plain-English advice on what to
   price the item at, how to write the title, what to include in the
   description, what condition to select, how many photos to take, and shipping
   tips.

Output comes as easy-to-read Markdown or machine-friendly JSON.

---

## Who this is for

- Part-time eBay resellers and thrift flippers
- Anyone who sources inventory locally and sells on eBay
- Resellers who can't justify a Keepa or Terapeak subscription
- People who want data-driven pricing without spending hours on manual research

If you've ever bought something only to wonder later if you overpaid, or listed
an item that sat unsold for weeks, this tool is for you.

---

## Installation

You need Python 3.9 or newer.

From this folder:

```bash
pip install -e .
```

That installs the `ebay-research` command on your system.

Or, if you'd rather not install anything, run it straight from the folder:

```bash
python -m ebay_research_assistant.cli --help
```

---

## Step-by-step: your first research session

### Step 1: Get your sold listings out of eBay

Export your sold items from eBay as a CSV or JSON file. You can usually find
this under eBay → Sold → Download/export.

The tool looks for these columns (names don't have to match exactly):

| Column | What it is | Example |
|--------|------------|---------|
| `item_id` | eBay's ID for the item | `123456789` |
| `title` | Item title | `Sony WH-1000XM4 headphones` |
| `price` | Sold price | `120.00` |
| `sold_date` | Date it sold | `2026-01-15` |
| `condition` | (optional) Condition | `Used` |
| `category` | (optional) eBay category | `Electronics` |
| `url` | (optional) Listing URL | `https://ebay.com/itm/123456789` |

A minimal CSV looks like this:

```csv
item_id,title,price,sold_date
111,Sony WH-1000XM4 headphones,120.00,2026-01-05
112,Sony WH-1000XM4 headphones,135.00,2026-01-12
```

Save it as `sold.csv`.

### Step 2: Import your sold listings

```bash
ebay-research import sold.csv --db my_research.db
```

You should see something like:

```
Imported 2 sold listings into my_research.db
```

This creates a local SQLite file called `my_research.db` on your computer.
Nothing goes to the cloud.

### Step 3: See the price trend

```bash
ebay-research trend "Sony WH-1000XM4" --db my_research.db --period month
```

Sample output:

```
period_start | period_end | sales | min | max | avg | median | currency
--------------------------------------------------------------------------
2026-01-01   | 2026-01-31 | 2     | 120.0 | 135.0 | 127.5 | 127.5 | USD
```

This tells you the item sold twice in January, averaging $127.50. Run it again
next month and you'll see whether prices are going up, down, or staying flat.

### Step 4: Check demand

```bash
ebay-research demand "Sony WH-1000XM4" --db my_research.db
```

If you have Ollama running locally, it asks your model whether demand is high,
medium, or low — based only on your sold-listing data. If Ollama isn't running,
the tool uses simple offline rules instead, so you still get an answer.

Sample output:

```
# Demand Analysis: Sony WH-1000XM4

## Demand level
medium

## Summary
Moderate demand: 2 sales with a stable price trend. List at the median price
and expect a normal time to sell.
```

### Step 5: Get listing suggestions

```bash
ebay-research optimize "Sony WH-1000XM4" --db my_research.db --format markdown
```

This prints a complete Markdown report with:

- **Pricing** — suggested price and why
- **Title** — suggested title and writing tips
- **Description** — a structure you can follow
- **Condition** — which eBay condition to pick
- **Photos** — how many and what to shoot
- **Shipping** — free shipping, weighing, labels
- **Demand** — what the AI (or fallback) thinks
- **Overall recommendation** — a one-paragraph summary

Save it to a file if you like:

```bash
ebay-research optimize "Sony WH-1000XM4" --db my_research.db --format markdown > listing_report.md
```

Or get JSON for use in scripts or spreadsheets:

```bash
ebay-research optimize "Sony WH-1000XM4" --db my_research.db --format json --output report.json
```

### Step 6: One command does it all

The `report` command is the same as `optimize` — just a handy alias:

```bash
ebay-research report "Sony WH-1000XM4" --db my_research.db --format markdown
```

---

## Configuration reference

| Option | Default | What it does |
|--------|---------|--------------|
| `--db` | `ebay_research.db` | Path to your local SQLite database file |
| `--period` | `month` | Group sales by `day`, `week`, `month`, or `year` |
| `--endpoint` | `http://localhost:11434/api/chat` | OpenAI-compatible chat endpoint (Ollama by default) |
| `--model` | `llama3.2` | Model name to ask for demand analysis |
| `--format` | `markdown` | Output format: `markdown`, `json`, or `text` |
| `--output` | (print to screen) | Write output to a file instead |

---

## Using Ollama (recommended, but optional)

Ollama is free and runs AI models on your own computer. No account, no API key,
no cloud.

1. Install Ollama from https://ollama.com/
2. Pull a model: `ollama pull llama3.2`
3. Start it: `ollama serve`
4. Run `ebay-research demand "Item Name" --db my_research.db`

If Ollama isn't available, don't worry — the tool still works. It falls back to
plain rules based on your sales volume and price direction. You get an answer
either way.

---

## Data format

The tool accepts CSV or JSON. Below are examples you can copy and adapt.

**CSV:**

```csv
item_id,title,price,sold_date,condition,category,url
111,Sony WH-1000XM4 headphones,120.00,2026-01-05,Used,Electronics,https://ebay.com/itm/111
112,Sony WH-1000XM4 headphones,135.00,2026-01-12,Used,Electronics,https://ebay.com/itm/112
```

**JSON:**

```json
{
  "listings": [
    {
      "item_id": "111",
      "title": "Sony WH-1000XM4 headphones",
      "price": "120.00",
      "sold_date": "2026-01-05",
      "condition": "Used",
      "category": "Electronics",
      "url": "https://ebay.com/itm/111"
    }
  ]
}
```

---

## Commands at a glance

| Command | What it does |
|---------|--------------|
| `import` | Bring sold listings from CSV/JSON into your local database |
| `trend` | Show price trends over time for an item |
| `demand` | Ask the AI (or offline rules) about demand level |
| `optimize` | Full listing optimization report |
| `report` | Same as `optimize` (handy alias) |

Run `ebay-research <command> --help` for details on any command.

---

## License

MIT License — see [LICENSE](LICENSE) for details.

Copyright (c) 2026 Asdale Dynamics, LLC
