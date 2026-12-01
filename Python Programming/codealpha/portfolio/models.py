"""Portfolio data types."""

from dataclasses import dataclass, field
from decimal import Decimal

from .money import to_decimal


@dataclass
class Holding:
    """One position: a symbol and how many shares of it are held."""

    symbol: str
    quantity: Decimal
    currency: str = "USD"
    average_cost: Decimal = None      # optional, for profit/loss later

    def __post_init__(self):
        self.symbol = str(self.symbol).upper().strip()
        if not self.symbol:
            raise ValueError("a holding needs a symbol")
        self.quantity = to_decimal(self.quantity)
        if self.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
        if self.average_cost is not None:
            self.average_cost = to_decimal(self.average_cost)

    def value_in(self, price):
        """Market value of this position at the given unit price."""
        return to_decimal(price) * self.quantity


@dataclass
class ValuationRow:
    symbol: str
    quantity: Decimal
    price: Decimal = None
    currency: str = "-"
    value: Decimal = None             # expressed in the display currency
    source: str = "-"
    note: str = ""

    @property
    def priced(self):
        return self.price is not None


@dataclass
class Valuation:
    rows: list = field(default_factory=list)
    total: Decimal = Decimal("0")
    currency: str = "USD"
    unpriced: list = field(default_factory=list)

    @property
    def holdings_count(self):
        return len(self.rows)
