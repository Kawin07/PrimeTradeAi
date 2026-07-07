import logging
import re
from bot.exceptions import ValidationError
logger = logging.getLogger(__name__)
VALID_SIDES = {'BUY', 'SELL'}
VALID_ORDER_TYPES = {'MARKET', 'LIMIT', 'STOP_MARKET'}
SYMBOL_PATTERN = re.compile('^[A-Z0-9]{2,20}$')

def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.strip():
        raise ValidationError('symbol', 'Symbol cannot be empty.')
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError('symbol', f"Invalid symbol '{symbol}'. Must be 2-20 alphanumeric characters (e.g., BTCUSDT).")
    return symbol

def validate_side(side: str) -> str:
    if not side or not side.strip():
        raise ValidationError('side', 'Side cannot be empty.')
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError('side', f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}.")
    return side

def validate_order_type(order_type: str) -> str:
    if not order_type or not order_type.strip():
        raise ValidationError('order_type', 'Order type cannot be empty.')
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError('order_type', f"Invalid order type '{order_type}'. Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}.")
    return order_type

def validate_quantity(quantity: float) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError('quantity', f"Invalid quantity '{quantity}'. Must be a number.")
    if quantity <= 0:
        raise ValidationError('quantity', f'Quantity must be positive, got {quantity}.')
    return quantity

def validate_price(price: float | None, order_type: str) -> float | None:
    if order_type == 'LIMIT':
        if price is None:
            raise ValidationError('price', 'Price is required for LIMIT orders.')
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError('price', f"Invalid price '{price}'. Must be a number.")
        if price <= 0:
            raise ValidationError('price', f'Price must be positive, got {price}.')
        return price
    if order_type == 'MARKET' and price is not None:
        logger.warning('Price is ignored for MARKET orders (provided: %s).', price)
    return None

def validate_stop_price(stop_price: float | None, order_type: str) -> float | None:
    if order_type == 'STOP_MARKET':
        if stop_price is None:
            raise ValidationError('stop_price', 'Stop price is required for STOP_MARKET orders.')
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError('stop_price', f"Invalid stop price '{stop_price}'. Must be a number.")
        if stop_price <= 0:
            raise ValidationError('stop_price', f'Stop price must be positive, got {stop_price}.')
        return stop_price
    if stop_price is not None and order_type != 'STOP_MARKET':
        logger.warning('Stop price is ignored for %s orders (provided: %s).', order_type, stop_price)
    return None

def validate_order_params(symbol: str, side: str, order_type: str, quantity: float, price: float | None=None, stop_price: float | None=None) -> dict:
    validated_type = validate_order_type(order_type)
    result = {'symbol': validate_symbol(symbol), 'side': validate_side(side), 'order_type': validated_type, 'quantity': validate_quantity(quantity), 'price': validate_price(price, validated_type), 'stop_price': validate_stop_price(stop_price, validated_type)}
    logger.debug('Validated order params: %s', result)
    return result