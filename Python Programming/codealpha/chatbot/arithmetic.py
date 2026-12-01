"""Safe arithmetic for the chatbot.

Users type things like "what is 12 * (3 + 4)". eval() would answer that, and
would also happily run whatever else was typed - so this walks the expression
with ast instead and only accepts numbers and arithmetic operators.
"""

import ast
import operator
import re
from decimal import Decimal, DivisionByZero, InvalidOperation

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.Pow: operator.pow,
}

_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

MAX_EXPONENT = 100
MAX_INPUT_LENGTH = 120

# A maths-ish question: digits with at least one operator.
_ARITHMETIC_RE = re.compile(r"^[\d\s+\-*/%.()]+$")
_PREFIXES = (
    "what is", "whats", "what's", "calculate", "compute", "how much is",
    "solve", "evaluate", "=",
)


class UnsafeExpression(ValueError):
    """The expression contains something that isn't plain arithmetic."""


def looks_like_arithmetic(text):
    cleaned = _strip_prefix(text)
    if not cleaned or len(cleaned) > MAX_INPUT_LENGTH:
        return False
    if not _ARITHMETIC_RE.match(cleaned):
        return False
    return any(op in cleaned for op in "+-*/%") and any(ch.isdigit() for ch in cleaned)


def _strip_prefix(text):
    cleaned = (text or "").strip()
    lowered = cleaned.lower()
    for prefix in _PREFIXES:
        if lowered.startswith(prefix):
            cleaned = cleaned[len(prefix):].strip().lstrip(":=").strip()
            break
    return cleaned.rstrip("?.! ").strip()


def _evaluate(node):
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise UnsafeExpression("only numbers are allowed")
        return node.value
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_BINOPS:
            raise UnsafeExpression("unsupported operator")
        left, right = _evaluate(node.left), _evaluate(node.right)
        if op_type is ast.Pow and abs(right) > MAX_EXPONENT:
            raise UnsafeExpression("exponent too large")
        if op_type in (ast.Div, ast.FloorDiv, ast.Mod) and right == 0:
            raise UnsafeExpression("division by zero")
        return _ALLOWED_BINOPS[op_type](left, right)
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_UNARY:
            raise UnsafeExpression("unsupported operator")
        return _ALLOWED_UNARY[op_type](_evaluate(node.operand))
    raise UnsafeExpression("only numbers and + - * / %% ** are allowed")


def calculate(text):
    """Evaluate a plain arithmetic expression. Raises UnsafeExpression."""
    expression = _strip_prefix(text)
    if not expression:
        raise UnsafeExpression("nothing to calculate")
    if len(expression) > MAX_INPUT_LENGTH:
        raise UnsafeExpression("expression too long")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise UnsafeExpression("that isn't a valid expression") from exc

    try:
        result = _evaluate(tree)
    except (ZeroDivisionError, OverflowError) as exc:
        raise UnsafeExpression("the numbers get out of hand") from exc

    return _format(result)


def _format(value):
    # Integers stay integers; floats get trimmed so 0.30000000000000004
    # doesn't show up in a chat window.
    if isinstance(value, int):
        return str(value)

    # Kill binary float noise: 0.1 + 0.2 should read as 0.3, not
    # 0.30000000000000004, in a chat window.
    value = round(value, 12)

    if value == int(value) and abs(value) < 1e16:
        return str(int(value))
    try:
        decimal_value = Decimal(str(value)).normalize()
    except (InvalidOperation, DivisionByZero):
        return str(value)
    return "{:f}".format(decimal_value).rstrip("0").rstrip(".")
