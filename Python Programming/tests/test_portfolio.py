"""Tests for money maths, valuation, price providers, exports and input parsing."""

import json
from decimal import Decimal

import pytest

from codealpha.portfolio.cli import parse_position
from codealpha.portfolio.money import format_money, format_quantity, to_decimal
from codealpha.portfolio.models import Holding
from codealpha.portfolio.prices import (
    CachedPriceProvider,
    FallbackPriceProvider,
    FxConverter,
    OfflinePriceProvider,
    Quote,
    StooqPriceProvider,
)
from codealpha.portfolio.reporting import to_text, write_any
from codealpha.portfolio.service import Portfolio


# --------------------------------------------------------------------- money

def test_decimal_from_float_is_exact():
    assert to_decimal(0.1) + to_decimal(0.2) == Decimal("0.3")


def test_decimal_rejects_junk():
    with pytest.raises(ValueError):
        to_decimal("not money")


def test_decimal_rejects_booleans():
    with pytest.raises(ValueError):
        to_decimal(True)


def test_decimal_strips_commas():
    assert to_decimal("1,234.50") == Decimal("1234.50")


def test_format_usd():
    assert format_money("1234567.5", "USD") == "$1,234,567.50"


def test_format_inr_uses_lakh_grouping():
    assert format_money("12345678.9", "INR") == "\u20b91,23,45,678.90"


def test_format_inr_small_amount():
    assert format_money(2950, "INR") == "\u20b92,950.00"


def test_format_negative():
    assert format_money("-1500.25", "INR") == "-\u20b91,500.25"


def test_format_rounds_half_up():
    assert format_money("2.345", "USD") == "$2.35"


def test_format_quantity_hides_trailing_zeros():
    assert format_quantity("10.00") == "10"
    assert format_quantity("2.5") == "2.5"


# -------------------------------------------------------------------- models

def test_holding_uppercases_symbol():
    assert Holding("aapl", 5).symbol == "AAPL"


@pytest.mark.parametrize("symbol,quantity", [("", 5), ("AAPL", 0), ("AAPL", -3)])
def test_invalid_holdings_are_rejected(symbol, quantity):
    with pytest.raises(ValueError):
        Holding(symbol, quantity)


def test_holding_value():
    assert Holding("AAPL", 10).value_in(Decimal("180")) == Decimal("1800")


# ------------------------------------------------------------------- service

def test_add_combines_same_symbol():
    portfolio = Portfolio()
    portfolio.add("AAPL", 10)
    portfolio.add("aapl", 5)
    assert len(portfolio) == 1
    assert portfolio.holdings[0].quantity == Decimal("15")


def test_reduce_sells_shares():
    portfolio = Portfolio()
    portfolio.add("AAPL", 10)
    portfolio.reduce("AAPL", 4)
    assert portfolio.holdings[0].quantity == Decimal("6")


def test_reduce_to_zero_removes_position():
    portfolio = Portfolio()
    portfolio.add("AAPL", 10)
    portfolio.reduce("AAPL", 10)
    assert len(portfolio) == 0


def test_cannot_sell_more_than_held():
    portfolio = Portfolio()
    portfolio.add("AAPL", 10)
    with pytest.raises(ValueError):
        portfolio.reduce("AAPL", 11)


def test_remove_unknown_symbol_raises():
    with pytest.raises(KeyError):
        Portfolio().remove("NOPE")


class FakeProvider:
    def __init__(self, quotes):
        self.quotes = quotes

    def get(self, symbol):
        return self.quotes.get(symbol.upper())


class FakeFx:
    def __init__(self, rate):
        self.rate_value = Decimal(str(rate))

    def convert(self, amount, source, target):
        return to_decimal(amount) * self.rate_value


def test_valuation_total_is_exact():
    portfolio = Portfolio()
    portfolio.add("AAPL", 12)
    portfolio.add("TSLA", 5)
    provider = FakeProvider({
        "AAPL": Quote("AAPL", Decimal("180"), "USD", "test"),
        "TSLA": Quote("TSLA", Decimal("250"), "USD", "test"),
    })

    result = portfolio.valuate(provider, "USD")
    assert result.total == Decimal("3410.00")


def test_valuation_converts_currency():
    portfolio = Portfolio()
    portfolio.add("AAPL", 10)
    provider = FakeProvider({"AAPL": Quote("AAPL", Decimal("180"), "USD", "test")})

    result = portfolio.valuate(provider, "INR", FakeFx(88))
    assert result.total == Decimal("158400.00")
    assert result.rows[0].value == Decimal("158400.00")


def test_unpriced_holdings_are_excluded_not_zeroed():
    portfolio = Portfolio()
    portfolio.add("AAPL", 1)
    portfolio.add("XYZ", 5)
    provider = FakeProvider({"AAPL": Quote("AAPL", Decimal("100"), "USD", "test")})

    result = portfolio.valuate(provider, "USD")
    assert result.total == Decimal("100.00")
    assert result.unpriced == ["XYZ"]
    unpriced_row = [r for r in result.rows if r.symbol == "XYZ"][0]
    assert unpriced_row.value is None
    assert unpriced_row.note


# -------------------------------------------------------------------- prices

def test_offline_provider_knows_its_symbols():
    provider = OfflinePriceProvider()
    assert "AAPL" in provider.known_symbols()
    assert provider.get("aapl").price == Decimal("180")
    assert provider.get("NOPE") is None


def test_stooq_parses_csv():
    csv_text = ("Symbol,Date,Time,Open,High,Low,Close,Volume\n"
                "AAPL.US,2024-01-02,22:00:14,185.0,186.5,183.2,185.64,50000000\n")
    assert StooqPriceProvider.parse_close(csv_text) == Decimal("185.64")


@pytest.mark.parametrize("text", [
    "", "Symbol,Date\nAAPL.US,2024-01-02\n",
    "Symbol,Date,Time,Open,High,Low,Close,Volume\nAAPL.US,N/D,N/D,N/D,N/D,N/D,N/D,N/D\n",
    "garbage",
])
def test_stooq_returns_none_on_bad_data(text):
    assert StooqPriceProvider.parse_close(text) is None


def test_stooq_handles_network_failure():
    def boom(url, timeout):
        raise OSError("offline")

    assert StooqPriceProvider(fetcher=boom).get("AAPL") is None


def test_stooq_uses_known_ticker_and_currency():
    seen = {}

    def fake(url, timeout):
        seen["url"] = url
        return ("Symbol,Date,Time,Open,High,Low,Close,Volume\n"
                "INFY.IN,2024-01-02,10:00:00,1500,1520,1490,1510,1000\n")

    quote = StooqPriceProvider(fetcher=fake).get("INFY")
    assert "infy.in" in seen["url"]
    assert quote.currency == "INR"
    assert quote.price == Decimal("1510")


def test_cache_serves_second_call(tmp_path):
    calls = []

    class Counting:
        name = "counting"

        def known_symbols(self):
            return ["AAPL"]

        def get(self, symbol):
            calls.append(symbol)
            return Quote(symbol, Decimal("100"), "USD", "counting")

    cache = CachedPriceProvider(Counting(), cache_path=tmp_path / "c.json")
    cache.get("AAPL")
    cache.get("AAPL")
    assert len(calls) == 1


def test_cache_expires_after_ttl(tmp_path):
    calls = []
    now = {"t": 1000.0}

    class Counting:
        name = "counting"

        def known_symbols(self):
            return ["AAPL"]

        def get(self, symbol):
            calls.append(symbol)
            return Quote(symbol, Decimal("100"), "USD", "counting")

    cache = CachedPriceProvider(Counting(), cache_path=tmp_path / "c.json",
                                ttl_seconds=10, clock=lambda: now["t"])
    cache.get("AAPL")
    now["t"] += 11
    cache.get("AAPL")
    assert len(calls) == 2


def test_fallback_provider_uses_offline_when_live_fails():
    class Dead:
        name = "dead"

        def known_symbols(self):
            return []

        def get(self, symbol):
            return None

    quote = FallbackPriceProvider(Dead(), OfflinePriceProvider()).get("AAPL")
    assert quote.price == Decimal("180")
    assert quote.source == "offline"


# ------------------------------------------------------------------------ fx

def test_fx_identity():
    assert FxConverter(use_live=False).rate("USD", "USD") == Decimal("1")


def test_fx_uses_live_rate():
    def fake(url, timeout):
        return json.dumps({"base": "USD", "rates": {"INR": 84.25}})

    assert FxConverter(fetcher=fake).rate("USD", "INR") == Decimal("84.25")


def test_fx_falls_back_when_api_fails():
    def boom(url, timeout):
        raise OSError("no network")

    converter = FxConverter(fetcher=boom, rates={"USD": Decimal("1"),
                                                "INR": Decimal("88")})
    assert converter.rate("USD", "INR") == Decimal("88")


def test_fx_inverse_from_fallback():
    converter = FxConverter(use_live=False, rates={"USD": Decimal("1"),
                                                   "INR": Decimal("80")})
    assert converter.rate("INR", "USD") == Decimal("1") / Decimal("80")


def test_fx_convert():
    converter = FxConverter(use_live=False, rates={"USD": Decimal("1"),
                                                   "INR": Decimal("88")})
    assert converter.convert("10", "USD", "INR") == Decimal("880")


# ----------------------------------------------------------------- reporting

@pytest.fixture
def valuation():
    portfolio = Portfolio()
    portfolio.add("AAPL", 10)
    provider = FakeProvider({"AAPL": Quote("AAPL", Decimal("180"), "USD", "test")})
    return portfolio.valuate(provider, "USD")


def test_text_report_contains_total(valuation):
    text = to_text(valuation)
    assert "$1,800.00" in text
    assert "Total investment" in text


def test_export_csv(valuation, tmp_path):
    path = write_any(valuation, tmp_path / "out.csv")
    lines = path.read_text().strip().splitlines()
    assert lines[0].startswith("Symbol,Quantity")
    assert lines[1].startswith("AAPL,10,180,USD,1800.00")
    assert lines[-1].startswith("TOTAL")


def test_export_json(valuation, tmp_path):
    path = write_any(valuation, tmp_path / "out.json")
    payload = json.loads(path.read_text())
    assert payload["currency"] == "USD"
    assert payload["total"] == "1800.00"
    assert payload["holdings"][0]["symbol"] == "AAPL"


def test_export_txt(valuation, tmp_path):
    path = write_any(valuation, tmp_path / "out.txt")
    assert "Total investment" in path.read_text()


def test_export_rejects_unknown_extension(valuation, tmp_path):
    with pytest.raises(ValueError):
        write_any(valuation, tmp_path / "out.xlsx")


# --------------------------------------------------------------- input parse

@pytest.mark.parametrize("text,expected", [
    ("AAPL 10", ("AAPL", Decimal("10"))),
    ("aapl:25", ("AAPL", Decimal("25"))),
    ("TSLA,5", ("TSLA", Decimal("5"))),
    ("  RELIANCE   12.5  ", ("RELIANCE", Decimal("12.5"))),
])
def test_parse_position(text, expected):
    assert parse_position(text) == expected


@pytest.mark.parametrize("text", ["", "AAPL", "10", "AAPL ten", "AAPL 0"])
def test_parse_position_rejects_junk(text):
    with pytest.raises(ValueError):
        parse_position(text)


def test_cli_offline_demo_runs(tmp_path, capsys):
    from codealpha.portfolio.cli import main

    out = tmp_path / "p.csv"
    code = main(["--offline", "--demo", "--currency", "INR",
                 "--export", str(out)])
    assert code == 0
    assert out.exists()
    assert "TOTAL" in out.read_text()


def test_cli_without_holdings_returns_error(monkeypatch):
    from codealpha.portfolio import cli

    monkeypatch.setattr("builtins.input", lambda *a: "")
    assert cli.main(["--offline"]) == 1
