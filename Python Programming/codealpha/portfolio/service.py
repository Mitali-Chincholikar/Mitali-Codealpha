"""Portfolio logic: holds positions and values them.

No printing and no prompts here, so the maths can be tested directly.
"""

from decimal import Decimal

from .models import Holding, Valuation, ValuationRow
from .money import quantize, to_decimal


class Portfolio:
    def __init__(self, currency="USD"):
        self.currency = currency.upper()
        self._holdings = {}

    # ------------------------------------------------------------- contents

    def add(self, symbol, quantity):
        """Add shares, combining with an existing position."""
        holding = Holding(symbol, quantity)
        key = holding.symbol
        if key in self._holdings:
            self._holdings[key].quantity += holding.quantity
        else:
            self._holdings[key] = holding
        return self._holdings[key]

    def remove(self, symbol):
        key = str(symbol).upper().strip()
        if key not in self._holdings:
            raise KeyError(key)
        return self._holdings.pop(key)

    def reduce(self, symbol, quantity):
        """Sell some shares; remove the position when it hits zero."""
        key = str(symbol).upper().strip()
        if key not in self._holdings:
            raise KeyError(key)
        quantity = to_decimal(quantity)
        if quantity <= 0:
            raise ValueError("quantity must be greater than zero")

        holding = self._holdings[key]
        if quantity > holding.quantity:
            raise ValueError("can't sell %s shares of %s, you hold %s"
                             % (quantity, key, holding.quantity))
        holding.quantity -= quantity
        if holding.quantity == 0:
            del self._holdings[key]
            return None
        return holding

    def clear(self):
        self._holdings.clear()

    def __len__(self):
        return len(self._holdings)

    def __contains__(self, symbol):
        return str(symbol).upper().strip() in self._holdings

    @property
    def symbols(self):
        return sorted(self._holdings)

    @property
    def holdings(self):
        return [self._holdings[s] for s in self.symbols]

    @property
    def total_shares(self):
        return sum((h.quantity for h in self._holdings.values()), Decimal("0"))

    # ------------------------------------------------------------ valuation

    def valuate(self, price_provider, display_currency="USD", fx=None):
        """Price every holding, converting into one display currency."""
        display_currency = display_currency.upper()
        rows = []
        total = Decimal("0")
        unpriced = []

        for holding in self.holdings:
            quote = price_provider.get(holding.symbol)

            if quote is None:
                rows.append(ValuationRow(
                    symbol=holding.symbol,
                    quantity=holding.quantity,
                    note="no price available",
                ))
                unpriced.append(holding.symbol)
                continue

            raw_value = holding.value_in(quote.price)

            if quote.currency == display_currency or fx is None:
                converted = raw_value
            else:
                converted = fx.convert(raw_value, quote.currency, display_currency)

            value = quantize(converted)
            rows.append(ValuationRow(
                symbol=holding.symbol,
                quantity=holding.quantity,
                price=quote.price,
                currency=quote.currency,
                value=value,
                source=quote.source,
            ))
            total += value

        return Valuation(
            rows=rows,
            total=quantize(total),
            currency=display_currency,
            unpriced=unpriced,
        )
