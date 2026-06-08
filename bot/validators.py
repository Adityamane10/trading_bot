"""Input validation module."""


class ValidationError(Exception):
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.upper().strip()
    if not symbol.endswith("USDT"):
        raise ValidationError(f"Symbol '{symbol}' must end with USDT (USDT-M futures only).")
    base = symbol[:-4]
    if not base or not base.isalpha():
        raise ValidationError(f"Symbol '{symbol}' has an invalid base asset.")
    return symbol


def validate_side(side: str) -> str:
    side = side.upper().strip()
    if side not in ("BUY", "SELL"):
        raise ValidationError(f"Side must be BUY or SELL, got '{side}'.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper().strip()
    if order_type not in ("MARKET", "LIMIT", "STOP"):
        raise ValidationError(f"Order type must be MARKET, LIMIT, or STOP, got '{order_type}'.")
    return order_type


def validate_stop_price(stop_price: str) -> float:
    try:
        sp = float(stop_price)
    except ValueError:
        raise ValidationError(f"Stop price '{stop_price}' is not a valid number.")
    if sp <= 0:
        raise ValidationError(f"Stop price must be positive, got '{stop_price}'.")
    return sp


def validate_quantity(quantity: str) -> float:
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Quantity '{quantity}' is not a valid number.")
    if qty <= 0:
        raise ValidationError(f"Quantity must be positive, got '{quantity}'.")
    return qty


def validate_price(price: str) -> float:
    try:
        p = float(price)
    except ValueError:
        raise ValidationError(f"Price '{price}' is not a valid number.")
    if p <= 0:
        raise ValidationError(f"Price must be positive, got '{price}'.")
    return p
