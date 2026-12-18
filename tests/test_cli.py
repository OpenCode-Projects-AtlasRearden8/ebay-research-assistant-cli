"""Tests for the CLI - offline, using tmp-path SQLite stores."""

from __future__ import annotations

import json

from ebay_research_assistant.cli import main


def _run(args):
    return main(args)


def test_import_csv(tmp_path):
    csv_path = tmp_path / "sold.csv"
    csv_path.write_text(
        "item_id,title,price,sold_date\n"
        "1,Widget,10.00,2026-01-01\n"
        "2,Gadget,20.00,2026-01-02\n",
        encoding="utf-8",
    )
    db_path = tmp_path / "test.db"
    rc = _run(["import", str(csv_path), "--db", str(db_path)])
    assert rc == 0


def test_import_json(tmp_path):
    json_path = tmp_path / "sold.json"
    json_path.write_text(
        '{"listings": [{"item_id": "1", "title": "Widget", "price": "10.00", "sold_date": "2026-01-01"}]}',
        encoding="utf-8",
    )
    db_path = tmp_path / "test2.db"
    rc = _run(["import", str(json_path), "--db", str(db_path)])
    assert rc == 0


def test_trend_and_optimize(tmp_path, capsys):
    db_path = tmp_path / "test3.db"
    csv_path = tmp_path / "sold.csv"
    csv_path.write_text(
        "item_id,title,price,sold_date\n"
        "1,Sony Headphones,100.00,2026-01-01\n"
        "2,Sony Headphones,110.00,2026-01-02\n"
        "3,Sony Headphones,120.00,2026-02-01\n"
        "4,Sony Headphones,130.00,2026-02-02\n"
        "5,Sony Headphones,140.00,2026-03-01\n"
        "6,Sony Headphones,150.00,2026-03-02\n",
        encoding="utf-8",
    )
    assert _run(["import", str(csv_path), "--db", str(db_path)]) == 0

    assert _run(["trend", "Sony", "--db", str(db_path), "--format", "text"]) == 0

    assert _run(["optimize", "Sony Headphones", "--db", str(db_path), "--format", "markdown"]) == 0
    captured = capsys.readouterr()
    assert "# eBay Listing Optimization: Sony Headphones" in captured.out
    assert "## 📊 Demand Analysis" in captured.out
    assert "$" in captured.out


def test_optimize_json_format(tmp_path, capsys):
    db_path = tmp_path / "test4.db"
    csv_path = tmp_path / "sold.csv"
    csv_path.write_text(
        "item_id,title,price,sold_date\n"
        "1,Sony Headphones,100.00,2026-01-01\n",
        encoding="utf-8",
    )
    assert _run(["import", str(csv_path), "--db", str(db_path)]) == 0
    assert _run(["optimize", "Sony Headphones", "--db", str(db_path), "--format", "json"]) == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["item"] == "Sony Headphones"


def test_report_command(tmp_path, capsys):
    db_path = tmp_path / "test5.db"
    csv_path = tmp_path / "sold.csv"
    csv_path.write_text(
        "item_id,title,price,sold_date\n"
        "1,Sony Headphones,100.00,2026-01-01\n",
        encoding="utf-8",
    )
    assert _run(["import", str(csv_path), "--db", str(db_path)]) == 0
    assert _run(["report", "Sony Headphones", "--db", str(db_path)]) == 0
    captured = capsys.readouterr()
    assert "# eBay Listing Optimization: Sony Headphones" in captured.out


def test_demand_fallback_output(tmp_path, capsys):
    db_path = tmp_path / "test6.db"
    csv_path = tmp_path / "sold.csv"
    csv_path.write_text(
        "item_id,title,price,sold_date\n"
        "1,Sony Headphones,100.00,2026-01-01\n",
        encoding="utf-8",
    )
    assert _run(["import", str(csv_path), "--db", str(db_path)]) == 0
    assert _run(["demand", "Sony Headphones", "--db", str(db_path), "--endpoint", "http://localhost:1"]) == 0
    captured = capsys.readouterr()
    assert "Demand level" in captured.out
