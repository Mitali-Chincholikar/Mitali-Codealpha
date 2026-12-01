"""Price sources.

Three providers, all behind the same tiny interface:

* OfflinePriceProvider - a hardcoded table (what the PDF asked for)
* StooqPriceProvider   - live quotes from stooq.com, free and key-free
* CachedPriceProvider  - wraps either one with a TTL disk cache

Plus an FX layer so a portfolio mixing US and Indian stocks can be totalled in
one currency (Frankfurter, also free and key-free).
"""

import csv
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from .. import config
from .money import to_decimal


@dataclass(frozen=True)
class Quote:
    symbol: str
    price: Decimal
    currency: str
    source: str

    def as_dict(self):
        return {
            "symbol": self.symbol,
            "price": str(self.price),
            "currency": self.currency,
            "source": self.source,
        }


# --------------------------------------------------------------------- offline

OFFLINE_QUOTES = {
    "AAPL": Quote("AAPL", Decimal("180"), "USD", "offline"),
    "TSLA": Quote("TSLA", Decimal("250"), "USD", "offline"),
    "GOOG": Quote("GOOG", Decimal("140"), "USD", "offline"),
    "MSFT": Quote("MSFT", Decimal("330"), "USD", "offline"),
    "AMZN": Quote("AMZN", Decimal("130"), "USD", "offline"),
    "INFY": Quote("INFY", Decimal("1550"), "INR", "offline"),
    "TCS": Quote("TCS", Decimal("3900"), "INR", "offline"),
    "RELIANCE": Quote("RELIANCE", Decimal("2950"), "INR", "offline"),
}


class OfflinePriceProvider:
    """The hardcoded dictionary the brief asked for."""

    name = "offline"

    def __init__(self, quotes=None):
        self._quotes = dict(quotes or OFFLINE_QUOTES)

    def known_symbols(self):
        return sorted(self._quotes)

    def get(self, symbol):
        quote = self._quotes.get(str(symbol).upper())
        return quote


# ------------------------------------------------------------------------ live

# Stooq tickers. Suffix .us = US listing in USD, .in = Indian listing in INR.
STOOQ_TICKERS = {
    "AAPL": ("aapl.us", "USD"),
    "TSLA": ("tsla.us", "USD"),
    "GOOG": ("goog.us", "USD"),
    "MSFT": ("msft.us", "USD"),
    "AMZN": ("amzn.us", "USD"),
    "META": ("meta.us", "USD"),
    "NVDA": ("nvda.us", "USD"),
    "INFY": ("infy.in", "INR"),
    "TCS": ("tcs.in", "INR"),
    "RELIANCE": ("reliance.in", "INR"),
}

STOOQ_URL = "https://stooq.com/q/l/?s={ticker}&f=sd2t2ohlcv&h&e=csv"


def _http_get(url, timeout):
    request = urllib.request.Request(
        url, headers={"User-Agent": "CodeAlpha-intern/2.0 (portfolio tracker)"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="ignore")


class StooqPriceProvider:
    """Live quotes. No API key, no signup, one CSV row per symbol."""

    name = "stooq"

    def __init__(self, fetcher=None, timeout=6.0):
        self._fetch = fetcher or _http_get
        self._timeout = timeout
        self.last_error = None

    def known_symbols(self):
        return sorted(STOOQ_TICKERS)

    def get(self, symbol):
        symbol = str(symbol).upper()
        ticker, currency = STOOQ_TICKERS.get(symbol, (symbol.lower() + ".us", "USD"))
        return self.get_by_ticker(symbol, ticker, currency)

    def get_by_ticker(self, symbol, ticker, currency="USD"):
        url = STOOQ_URL.format(ticker=ticker)
        try:
            text = self._fetch(url, self._timeout)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            self.last_error = str(exc)
            return None

        price = self.parse_close(text)
        if price is None:
            self.last_error = "no usable price in the response"
            return None
        return Quote(symbol, price, currency, self.name)

    @staticmethod
    def parse_close(text):
        """Pull the close price out of Stooq's CSV response.

        Returns None for "N/D" (Stooq's way of saying unknown symbol) or any
        response that isn't the shape we expect.
        """
        if not text or not text.strip():
            return None
        try:
            rows = list(csv.DictReader(io.StringIO(text)))
        except csv.Error:
            return None
        if not rows:
            return None

        row = {k.strip().lower(): (v or "").strip() for k, v in rows[0].items()}
        if row.get("close", "").upper() in ("", "N/D"):
            return None
        try:
            price = to_decimal(row["close"])
        except (KeyError, ValueError):
            return None
        return price if price > 0 else None


# ----------------------------------------------------------------------- cache

class CachedPriceProvider:
    """Remembers quotes on disk so repeat runs don't hammer the API."""

    def __init__(self, inner, cache_path=None, ttl_seconds=900, clock=time.time):
        self.inner = inner
        self.name = getattr(inner, "name", "cached")
        self._path = Path(cache_path or (Path(config.cache_dir()) / "portfolio_prices.json"))
        self._ttl = ttl_seconds
        self._clock = clock

    def known_symbols(self):
        return self.inner.known_symbols()

    def get(self, symbol):
        symbol = str(symbol).upper()
        cache = self._read()
        entry = cache.get(symbol)
        if entry and self._clock() - entry.get("at", 0) < self._ttl:
            return Quote(symbol, to_decimal(entry["price"]),
                         entry["currency"], entry.get("source", self.name))

        quote = self.inner.get(symbol)
        if quote is None:
            return None

        cache[symbol] = {
            "price": str(quote.price),
            "currency": quote.currency,
            "source": quote.source,
            "at": self._clock(),
        }
        self._write(cache)
        return quote

    def _read(self):
        try:
            with open(self._path, encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _write(self, data):
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._path.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            tmp.replace(self._path)
        except OSError:
            pass


class FallbackPriceProvider:
    """Try the live source, fall back to the offline table."""

    name = "live+offline"

    def __init__(self, primary, secondary=None):
        self.primary = primary
        self.secondary = secondary or OfflinePriceProvider()

    def known_symbols(self):
        tried = set(self.primary.known_symbols())
        tried.update(self.secondary.known_symbols())
        return sorted(tried)

    def get(self, symbol):
        quote = self.primary.get(symbol)
        if quote is not None:
            return quote
        return self.secondary.get(symbol)


# -------------------------------------------------------------------------- FX

# Fallback rates, only used when the FX API can't be reached.
FALLBACK_RATES = {"USD": Decimal("1"), "INR": Decimal("88"), "EUR": Decimal("0.92")}

FRANKFURTER_URL = "https://api.frankfurter.app/latest?from={base}&to={target}"


class FxConverter:
    """Converts between currencies, preferring live rates then fallback."""

    def __init__(self, fetcher=None, timeout=6.0, rates=None, use_live=True):
        self._fetch = fetcher or _http_get
        self._timeout = timeout
        self._rates = dict(rates or FALLBACK_RATES)
        self.use_live = use_live
        self.last_error = None

    def rate(self, source, target):
        source, target = source.upper(), target.upper()
        if source == target:
            return Decimal("1")

        if self.use_live:
            live = self._live_rate(source, target)
            if live is not None:
                return live

        if source == "USD" and target in self._rates:
            return to_decimal(self._rates[target])
        if target == "USD" and source in self._rates:
            return Decimal("1") / to_decimal(self._rates[source])
        if source in self._rates and target in self._rates:
            return (to_decimal(self._rates[target])
                    / to_decimal(self._rates[source]))
        raise ValueError("no exchange rate for %s -> %s" % (source, target))

    def _live_rate(self, source, target):
        url = FRANKFURTER_URL.format(
            base=urllib.parse.quote(source), target=urllib.parse.quote(target)
        )
        try:
            payload = json.loads(self._fetch(url, self._timeout))
            rate = payload["rates"][target]
            return to_decimal(rate)
        except (urllib.error.URLError, OSError, ValueError, KeyError, TypeError) as exc:
            self.last_error = str(exc)
            return None

    def convert(self, amount, source, target):
        amount = to_decimal(amount)
        if source.upper() == target.upper():
            return amount
        return amount * self.rate(source, target)
