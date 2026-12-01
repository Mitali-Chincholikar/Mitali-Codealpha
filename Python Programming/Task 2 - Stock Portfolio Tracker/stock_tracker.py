"""
Stock Portfolio Tracker - CodeAlpha Python Task 2

You type in a stock and how many shares you bought. The prices are hardcoded
in a dictionary (that's what the task asked for, no live API), and at the end
it adds everything up and saves the result to a text file.
"""

import csv
from datetime import datetime

# Hardcoded prices. These are rough numbers, not live market data.
STOCK_PRICES = {
    "AAPL": 180,
    "TSLA": 250,
    "GOOG": 140,
    "MSFT": 330,
    "AMZN": 130,
    "INFY": 1550,
}


def ask_quantity():
    # Keep asking until we get a whole number greater than zero.
    while True:
        raw = input("How many shares? ").strip()
        if raw == "":
            print("Please type a number.")
            continue
        try:
            qty = int(raw)
        except ValueError:
            print("That's not a number. Try again.")
            continue
        if qty <= 0:
            print("Quantity has to be more than zero.")
            continue
        return qty


def collect_holdings():
    holdings = {}

    print("Available stocks: " + ", ".join(sorted(STOCK_PRICES)))
    print("Type the stock name, or just press Enter when you're done.\n")

    while True:
        name = input("Stock name: ").strip().upper()
        if name == "":
            break

        if name not in STOCK_PRICES:
            print("I don't have a price for '%s'. Pick from the list above.\n"
                  % name)
            continue

        qty = ask_quantity()

        # If they enter the same stock twice, add the shares together.
        if name in holdings:
            holdings[name] += qty
            print("Added to your existing %s holding. Total %d shares.\n"
                  % (name, holdings[name]))
        else:
            holdings[name] = qty
            print("%d shares of %s at $%s each.\n"
                  % (qty, name, STOCK_PRICES[name]))

    return holdings


def show_summary(holdings):
    print("\n" + "-" * 52)
    print("%-8s %10s %8s %14s" % ("STOCK", "PRICE", "SHARES", "VALUE"))
    print("-" * 52)

    total = 0
    rows = []
    for name, qty in holdings.items():
        price = STOCK_PRICES[name]
        value = price * qty
        total += value
        rows.append((name, price, qty, value))
        print("%-8s %10s %8d %14s"
              % (name, "$%d" % price, qty, "$%s" % format(value, ",d")))

    print("-" * 52)
    print("%-8s %10s %8d %14s"
          % ("TOTAL", "", sum(holdings.values()), "$" + format(total, ",d")))
    print("-" * 52)

    return total, rows


def save_to_file(holdings, total, rows):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "Stock Portfolio Summary",
        "Generated: %s" % stamp,
        "",
        "%-8s %10s %8s %14s" % ("STOCK", "PRICE", "SHARES", "VALUE"),
    ]
    for name, price, qty, value in rows:
        lines.append("%-8s %10s %8d %14s"
                     % (name, "$%d" % price, qty, "$%s" % format(value, ",d")))
    lines.append("")
    lines.append("Total investment: $%s" % format(total, ",d"))

    with open("portfolio.txt", "w") as f:
        f.write("\n".join(lines) + "\n")

    # A csv copy too, in case it's easier to open in Excel.
    with open("portfolio.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Stock", "Price", "Shares", "Value"])
        for name, price, qty, value in rows:
            writer.writerow([name, price, qty, value])
        writer.writerow(["TOTAL", "", sum(holdings.values()), total])

    print("\nSaved both portfolio.txt and portfolio.csv in this folder.")


def main():
    print("=" * 52)
    print(" STOCK PORTFOLIO TRACKER")
    print("=" * 52)

    holdings = collect_holdings()

    if not holdings:
        print("\nYou didn't add any stocks, so there's nothing to total up.")
        return

    total, rows = show_summary(holdings)
    print("\nTotal investment value: $%s" % format(total, ",d"))
    save_to_file(holdings, total, rows)


if __name__ == "__main__":
    main()
