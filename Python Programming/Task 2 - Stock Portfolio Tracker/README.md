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

`stock_tracker.py`. You type a stock name and how many shares you bought, and
press Enter when you're done. It prints a small table of your holdings with the
value of each one, gives you the total, and saves the result.

I did the optional part too, so it writes two files:

- `portfolio.txt` — a readable summary with the date on it
- `portfolio.csv` — the same numbers in a format Excel can open

The prices are a hardcoded dictionary because the task said no live API. I used
a few well-known tickers plus INFY, and the numbers are rough.

```python
STOCK_PRICES = {
    "AAPL": 180,
    "TSLA": 250,
    "GOOG": 140,
    "MSFT": 330,
    "AMZN": 130,
    "INFY": 1550,
}
```

## How to run it

```
cd "Python Programming/Task 2 - Stock Portfolio Tracker"
python3 stock_tracker.py
```

## What it looks like

```
STOCK         PRICE   SHARES          VALUE
----------------------------------------------------
AAPL           $180       12         $2,160
TSLA           $250        5         $1,250
----------------------------------------------------
TOTAL                     17         $3,410
----------------------------------------------------

Total investment value: $3,410

Saved both portfolio.txt and portfolio.csv in this folder.
```

## How it works

Holdings live in a normal dictionary, `{ticker: quantity}`. Everything is
separated into small functions — `collect_holdings()`, `show_summary()`,
`save_to_file()` — so `main()` just calls them in order. That made the file
much easier to fix when I was testing it.

The total is just `price * quantity` added up per stock. For tidy output I used
old-style `%` formatting with fixed widths, and `format(value, ",d")` to put
commas in the big numbers.

## Things it handles

- A ticker that isn't in the dictionary — it shows the list again instead of
  crashing with a `KeyError`.
- Text where a number should be, and quantities of zero or below.
- Entering the same stock twice — the shares are added together instead of the
  second entry overwriting the first.

## What I learned

- `int()` on user input is not safe on its own. It needs a `try`/`except
  ValueError` around it, which is why `ask_quantity()` exists.
- Writing to a CSV file needs `newline=""` when you open it on Windows,
  otherwise you get blank lines between rows.
- Aligning columns with `%` formatting is fiddly but worth it — the plain
  comma-separated printout was hard to read.
