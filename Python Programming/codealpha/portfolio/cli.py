"""Command line front-end for the Stock Portfolio Tracker."""

import argparse
import re
import sys

from ..ui import make_ui
from .money import format_money, to_decimal
from .prices import (
    CachedPriceProvider,
    FallbackPriceProvider,
    FxConverter,
    OfflinePriceProvider,
    StooqPriceProvider,
)
from .reporting import table_rows, write_any
from .service import Portfolio

POSITION_PATTERN = re.compile(r"^\s*([A-Za-z][A-Za-z0-9.&-]*)\s*[:=,\s]\s*(\d+(?:\.\d+)?)\s*$")

DEMO_HOLDINGS = [("AAPL", "10"), ("TSLA", "5"), ("INFY", "20")]


def parse_position(text):
    """Parse 'AAPL 10', 'AAPL:10' or 'AAPL,10' into (symbol, quantity)."""
    match = POSITION_PATTERN.match(text or "")
    if not match:
        raise ValueError("try something like 'AAPL 10'")
    symbol, quantity = match.group(1).upper(), match.group(2)
    value = to_decimal(quantity)
    if value <= 0:
        raise ValueError("quantity must be more than zero")
    return symbol, value


def build_parser():
    parser = argparse.ArgumentParser(
        prog="portfolio",
        description="Stock Portfolio Tracker - CodeAlpha Python Task 2.",
        epilog="Prices come from the hardcoded table when offline, or from "
               "stooq.com (free, no key) when online.",
    )
    parser.add_argument("--offline", action="store_true",
                        help="use the built-in price table only, no network calls")
    parser.add_argument("--currency", default="INR",
                        help="currency to total the portfolio in (default: INR)")
    parser.add_argument("--add", action="append", default=[], metavar="SYM QTY",
                        help="add a holding without the prompt (repeatable)")
    parser.add_argument("--demo", action="store_true",
                        help="start with a few sample holdings")
    parser.add_argument("--export", metavar="PATH",
                        help="save the summary to .txt, .csv or .json")
    parser.add_argument("--list", action="store_true",
                        help="show the symbols with known prices and exit")
    parser.add_argument("--no-cache", action="store_true",
                        help="ignore the on-disk price cache")
    return parser


def show_available(ui):
    offline = OfflinePriceProvider()
    rows = []
    for symbol in offline.known_symbols():
        quote = offline.get(symbol)
        rows.append((symbol, format_money(quote.price, quote.currency),
                     quote.currency, quote.source))
    ui.table(["Symbol", "Reference price", "Currency", "Source"], rows,
             title="Symbols with a built-in price")


def collect_holdings(ui, portfolio, offline_only):
    """Prompt until the user stops adding positions."""
    if offline_only:
        ui.dim("Offline mode: only symbols in the built-in table can be priced.")

    ui.dim("Enter holdings as 'AAPL 10'. Press Enter on its own to finish, "
           "or type 'list'.")

    while True:
        raw = ui.ask("Holding")
        if raw is None or raw.strip() == "":
            break
        if raw.strip().lower() == "list":
            show_available(ui)
            continue

        try:
            symbol, quantity = parse_position(raw)
        except ValueError as exc:
            ui.warn(str(exc))
            continue

        holding = portfolio.add(symbol, quantity)
        ui.success("%s: %s shares (total %s)"
                   % (symbol, quantity, holding.quantity))

    return portfolio


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    ui = make_ui()

    ui.title("STOCK PORTFOLIO TRACKER",
             "CodeAlpha Python Task 2 - prices in %s" % args.currency.upper())

    if args.list:
        show_available(ui)
        return 0

    # --- price provider -----------------------------------------------------
    offline = OfflinePriceProvider()
    if args.offline:
        provider = offline
        ui.dim("Offline mode: using the built-in price table.")
    else:
        live = StooqPriceProvider()
        if args.no_cache:
            provider = FallbackPriceProvider(live, offline)
        else:
            provider = FallbackPriceProvider(
                CachedPriceProvider(live), offline
            )

    fx = FxConverter(use_live=not args.offline)

    # --- holdings -----------------------------------------------------------
    portfolio = Portfolio()

    for pair in args.add:
        try:
            symbol, quantity = parse_position(pair)
        except ValueError as exc:
            parser.error("bad --add value %r: %s" % (pair, exc))
        portfolio.add(symbol, quantity)

    if args.demo:
        for symbol, quantity in DEMO_HOLDINGS:
            portfolio.add(symbol, quantity)
        ui.dim("Loaded %d sample holdings." % len(DEMO_HOLDINGS))

    if not args.add and not args.demo:
        collect_holdings(ui, portfolio, args.offline)

    if not len(portfolio):
        ui.warn("No holdings entered, so there's nothing to value.")
        return 1

    # --- valuation ----------------------------------------------------------
    valuation = portfolio.valuate(provider, args.currency, fx)

    headers, rows = table_rows(valuation)
    ui.table(headers, rows, title="Your portfolio")
    ui.blank()
    ui.info("Total investment value: %s"
            % format_money(valuation.total, valuation.currency))

    if valuation.unpriced:
        ui.warn("Couldn't find a price for: %s" % ", ".join(valuation.unpriced))
        ui.dim("Those rows are excluded from the total, not counted as zero.")

    if args.export:
        try:
            path = write_any(valuation, args.export)
        except (ValueError, OSError) as exc:
            ui.error("Export failed: %s" % exc)
        else:
            ui.success("Saved to %s" % path)

    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
