# Task 2 — Stock Portfolio Tracker

Part of the CodeAlpha Python Programming internship.

## What the task asked for

> **Goal:** Build a simple stock tracker that calculates total investment based on manually defined stock prices.
>
> **Simplified Scope:**
> - User inputs stock names and quantity.
> - Use a hardcoded dictionary to define stock prices (e.g., `{"AAPL": 180, "TSLA": 250}`).
> - Display total investment value and optionally save the result in a `.txt` or `.csv` file.
>
> **Key Concepts Used:** dictionary, input/output, basic arithmetic, file handling (optional).

## What I built

The hardcoded dictionary is still there and still the default in offline mode —
but the tracker now also knows how to get real prices, and it handles the thing
that usually breaks homemade portfolio scripts: **mixing currencies**.

A portfolio with AAPL in dollars and INFY in rupees is normal for an Indian
investor. Adding those numbers together without converting them is just wrong,
so every holding is converted into one display currency before it's totalled.

Features beyond the minimum:

- **Live prices, no API key.** Quotes come from stooq.com; the built-in table
  is the fallback when the network or the symbol isn't available
- **Live FX conversion** via Frankfurter (also key-free), with offline rates as
  a fallback, so the total is always in one currency
- **Exact money maths** with `Decimal`, not floats — `0.1 + 0.2` will never
  make a total wrong by a paisa
- **Indian number grouping** — ₹1,23,45,678.90, not ₹12,345,678.90
- **Three export formats** chosen by extension: `.txt`, `.csv`, `.json`
- **Honest totals** — a holding with no price is shown as `n/a` and excluded
  from the total, not silently counted as zero
- **A price cache** with a TTL, so running it three times doesn't mean three
  rounds of API calls

## Files and what each one does

| File | Responsibility |
| --- | --- |
| `main.py` | Launcher for this folder |
| `codealpha/portfolio/money.py` | `Decimal` handling, rounding, currency formatting |
| `codealpha/portfolio/models.py` | `Holding`, `ValuationRow`, `Valuation` |
| `codealpha/portfolio/prices.py` | Offline / Stooq / cached / fallback providers, plus FX |
| `codealpha/portfolio/service.py` | `Portfolio`: add, reduce, remove, valuate |
| `codealpha/portfolio/reporting.py` | Table rows and `.txt` / `.csv` / `.json` writers |
| `codealpha/portfolio/cli.py` | Argument parsing, prompts, output |

## How to run it

```bash
cd "Python Programming/Task 2 - Stock Portfolio Tracker"

python3 main.py                                   # interactive, live prices
python3 main.py --offline --demo                  # no network, sample data
python3 main.py --list                            # symbols with built-in prices
python3 main.py --add "AAPL 10" --add "INFY 20" --export holdings.csv
python3 main.py --currency USD --export report.json
```

## What it looks like

```
Your portfolio
Symbol  Qty  Price      Value (INR)   Source
------  ---  ---------  ------------  -------
AAPL    10   $180.00    ₹1,58,400.00  offline
INFY    20   ₹1,550.00  ₹31,000.00    offline
TSLA    5    $250.00    ₹1,10,000.00  offline

Total investment value: ₹2,99,400.00
OK  Saved to holdings.csv
```

## Decisions worth explaining

**Why `Decimal`.** Floats can't represent 0.10 exactly. Multiply a few of those
by share counts and the total stops matching what the user can verify with a
calculator — which looks like a bug even when the code "works". Every amount is
a `Decimal` and only gets quantised for display.

**Why the provider interface.** `offline`, `stooq`, `cached` and `fallback` all
expose `get(symbol) -> Quote | None`. Swapping a data source is one line in the
CLI, and the valuation code never learns where a price came from. Adding a
paid provider later would mean one new class, nothing else.

**Why unpriced holdings aren't zero.** A missing price counted as 0 quietly
understates the portfolio. Those rows are marked `n/a`, listed separately, and
left out of the total, and the CLI says so explicitly.

**Why the CSV has both price currency and value currency.** A mixed-currency
row is meaningless otherwise — the exported file has to be auditable.

## Tests

55 tests in `tests/test_portfolio.py`:

```bash
cd "Python Programming"
python3 -m pytest tests/test_portfolio.py -v
```

They cover money formatting (including lakh grouping, rounding half-up and
negatives), valuation maths, currency conversion, unpriced handling, Stooq CSV
parsing (valid rows, `N/D`, empty, garbage), cache hits and expiry, FX live and
fallback paths, all three export formats, input parsing, and the CLI end to end.

## Known limitations

- Stooq is free and keyless, which means it's unofficial — if it changes shape,
  `parse_close()` returns `None` and the tracker falls back to the offline
  table rather than producing a wrong number.
- Prices are last-traded, not real-time ticks.
- Quantities are accepted as decimals but the tracker doesn't model fractional
  share rules, which differ by broker.
