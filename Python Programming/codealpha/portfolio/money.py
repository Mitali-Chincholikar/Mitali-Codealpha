"""Money handling.

Floats are the wrong type for money: 0.1 + 0.2 != 0.3, and a portfolio that
disagrees with itself by a paisa looks broken. Everything here uses Decimal and
quantises only when formatting.
"""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CURRENCY_SYMBOLS = {"USD": "$", "INR": "\u20b9", "EUR": "\u20ac", "GBP": "\u00a3"}

TWO_PLACES = Decimal("0.01")


def to_decimal(value):
    """Convert anything numeric to Decimal safely.

    Floats go via str() so 0.1 becomes Decimal('0.1') rather than the binary
    approximation.
    """
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool):
        raise ValueError("booleans are not amounts")
    try:
        return Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, ValueError, AttributeError) as exc:
        raise ValueError("not a number: %r" % (value,)) from exc


def quantize(amount):
    return to_decimal(amount).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def group_digits(number_string, indian=False):
    """Group an integer string into 1,234,567 or 12,34,567."""
    digits = number_string.lstrip("-")
    negative = number_string.startswith("-")

    if indian:
        if len(digits) > 3:
            head, tail = digits[:-3], digits[-3:]
            parts = []
            while len(head) > 2:
                parts.insert(0, head[-2:])
                head = head[:-2]
            if head:
                parts.insert(0, head)
            digits = ",".join(parts) + "," + tail
    else:
        digits = "{:,}".format(int(digits)) if digits else digits

    return "-" + digits if negative else digits


def format_money(amount, currency="INR"):
    """Format an amount with the right symbol and grouping."""
    amount = quantize(amount)
    text = "{:.2f}".format(abs(amount))
    whole, _, paise = text.partition(".")
    body = group_digits(whole, indian=(currency == "INR")) + "." + paise
    sign = "-" if amount < 0 else ""
    symbol = CURRENCY_SYMBOLS.get(currency, currency + " ")
    return "%s%s%s" % (sign, symbol, body)


def format_quantity(value):
    """Show whole shares without a trailing .00."""
    value = to_decimal(value)
    if value == value.to_integral_value():
        return str(int(value))
    return "%s" % value.normalize()
