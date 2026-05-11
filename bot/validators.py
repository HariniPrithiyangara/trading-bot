"""
validators.py
-------------
Pure input-validation functions.

Rules enforced:
- Symbol  : non-empty string, must end with 'USDT' (case-insensitive)
- Side    : must be 'BUY' or 'SELL'
- Type    : must be 'MARKET' or 'LIMIT'
- Quantity: finite positive float, max 6 decimal places
- Price   : required for LIMIT, must be a finite positive float

All functions raise ValueError with a user-readable message on failure.
No side-effects; no I/O.
"""

from __future__ import annotations
import math

_VALID_SIDES = {"BUY", "SELL"}
_VALID_TYPES = {"MARKET", "LIMIT"}
_MAX_DECIMALS = 6


def validate_symbol(symbol: str) -> str:
    """Return the upper-cased symbol if valid, otherwise raise ValueError."""
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Symbol must be a non-empty string (e.g., BTCUSDT).")
    symbol = symbol.strip().upper()
    if not symbol.endswith("USDT"):
        raise ValueError(
            f"Symbol '{symbol}' is not supported. "
            "Only USDT-M Futures are supported — symbol must end with 'USDT' (e.g., BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """Return 'BUY' or 'SELL', or raise ValueError."""
    if not isinstance(side, str) or not side.strip():
        raise ValueError("Side must be 'BUY' or 'SELL'.")
    side = side.strip().upper()
    if side not in _VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of: {', '.join(sorted(_VALID_SIDES))}.")
    return side


def validate_order_type(order_type: str) -> str:
    """Return 'MARKET' or 'LIMIT', or raise ValueError."""
    if not isinstance(order_type, str) or not order_type.strip():
        raise ValueError("Order type must be 'MARKET' or 'LIMIT'.")
    order_type = order_type.strip().upper()
    if order_type not in _VALID_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(_VALID_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    """Return quantity if valid, otherwise raise ValueError."""
    if not isinstance(quantity, (int, float)):
        raise ValueError("Quantity must be a number.")
    if math.isnan(quantity) or math.isinf(quantity):
        raise ValueError("Quantity must be a finite number.")
    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0 (got {quantity}).")
    # Round to maximum allowed decimal places to avoid Binance precision errors
    return round(float(quantity), _MAX_DECIMALS)


def validate_price(order_type: str, price: float | None) -> float | None:
    """
    For LIMIT orders, ensure price is a finite positive float.
    For MARKET orders, price is ignored and None is returned.
    """
    if order_type.upper() == "LIMIT":
        if price is None:
            raise ValueError("LIMIT orders require a --price argument.")
        if not isinstance(price, (int, float)):
            raise ValueError("Price must be a number.")
        if math.isnan(price) or math.isinf(price):
            raise ValueError("Price must be a finite number.")
        if price <= 0:
            raise ValueError(f"Price must be greater than 0 (got {price}).")
        return round(float(price), _MAX_DECIMALS)
    return None
