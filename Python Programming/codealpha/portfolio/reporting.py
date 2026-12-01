"""Turning a valuation into a table, a text file, a CSV or JSON."""

import csv
import json
from datetime import datetime
from pathlib import Path

from .money import format_money, format_quantity


def table_rows(valuation, show_source=True):
    """Rows ready for the UI table."""
    headers = ["Symbol", "Qty", "Price", "Value (%s)" % valuation.currency]
    if show_source:
        headers.append("Source")

    rows = []
    for row in valuation.rows:
        if row.priced:
            price_text = format_money(row.price, row.currency)
            value_text = format_money(row.value, valuation.currency)
        else:
            price_text = "-"
            value_text = "n/a"

        cells = [row.symbol, format_quantity(row.quantity), price_text, value_text]
        if show_source:
            cells.append(row.source)
        rows.append(tuple(cells))
    return headers, rows


def summary_lines(valuation):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "Stock Portfolio Summary",
        "Generated: %s" % stamp,
        "",
        "%-8s %10s %14s %16s %10s"
        % ("SYMBOL", "QTY", "PRICE", "VALUE (%s)" % valuation.currency, "SOURCE"),
    ]
    for row in valuation.rows:
        if row.priced:
            price = format_money(row.price, row.currency)
            value = format_money(row.value, valuation.currency)
        else:
            price, value = "-", "n/a"
        lines.append("%-8s %10s %14s %16s %10s"
                     % (row.symbol, format_quantity(row.quantity),
                        price, value, row.source))

    lines.append("")
    lines.append("Total investment: %s"
                 % format_money(valuation.total, valuation.currency))
    if valuation.unpriced:
        lines.append("Not priced: %s" % ", ".join(valuation.unpriced))
    return lines


def to_text(valuation):
    return "\n".join(summary_lines(valuation)) + "\n"


def write_csv(valuation, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Symbol", "Quantity", "Price", "PriceCurrency",
                         "Value", "ValueCurrency", "Source"])
        for row in valuation.rows:
            writer.writerow([
                row.symbol,
                str(row.quantity),
                "" if row.price is None else str(row.price),
                row.currency,
                "" if row.value is None else str(row.value),
                valuation.currency if row.value is not None else "",
                row.source,
            ])
        writer.writerow(["TOTAL", "", "", "", str(valuation.total),
                         valuation.currency, ""])
    return path


def write_json(valuation, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "currency": valuation.currency,
        "total": str(valuation.total),
        "holdings": [
            {
                "symbol": row.symbol,
                "quantity": str(row.quantity),
                "price": None if row.price is None else str(row.price),
                "price_currency": row.currency,
                "value": None if row.value is None else str(row.value),
                "source": row.source,
                "note": row.note,
            }
            for row in valuation.rows
        ],
        "unpriced": valuation.unpriced,
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def write_text(valuation, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_text(valuation), encoding="utf-8")
    return path


WRITERS = {".csv": write_csv, ".json": write_json, ".txt": write_text}


def write_any(valuation, path):
    """Pick the format from the file extension."""
    suffix = Path(path).suffix.lower()
    if suffix not in WRITERS:
        raise ValueError("unsupported export format %r (use .txt, .csv or .json)"
                         % suffix)
    return WRITERS[suffix](valuation, path)
