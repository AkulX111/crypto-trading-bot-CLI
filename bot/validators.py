"""
Input validation logic for CLI arguments.
Validates symbol format, side, order type, quantity, and price.
"""

import re
from typing import Optional

from bot.logging_config import setup_logger

logger = setup_logger("validators")

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}  # STOP_MARKET for stop-limit bonus
SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,10}USDT$")


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format.

    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)

    Returns:
        Uppercased symbol string

    Raises:
        ValidationError: If symbol format is invalid
    """
    symbol = symbol.upper().strip()
    if not SYMBOL_PATTERN.match(symbol):
        msg = (
            f"Invalid symbol '{symbol}'. "
            "Symbol must end with USDT (e.g., BTCUSDT, ETHUSDT)."
        )
        logger.error(msg)
        raise ValidationError(msg)
    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: Order side string (BUY or SELL)

    Returns:
        Uppercased side string

    Raises:
        ValidationError: If side is not BUY or SELL
    """
    side = side.upper().strip()
    if side not in VALID_SIDES:
        msg = f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        logger.error(msg)
        raise ValidationError(msg)
    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: Order type string (MARKET, LIMIT, STOP_MARKET)

    Returns:
        Uppercased order type string

    Raises:
        ValidationError: If order type is unsupported
    """
    order_type = order_type.upper().strip()
    if order_type not in VALID_ORDER_TYPES:
        msg = f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        logger.error(msg)
        raise ValidationError(msg)
    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Order quantity as float

    Returns:
        Validated quantity

    Raises:
        ValidationError: If quantity is not positive
    """
    if quantity <= 0:
        msg = f"Invalid quantity '{quantity}'. Quantity must be greater than 0."
        logger.error(msg)
        raise ValidationError(msg)
    logger.debug(f"Quantity validated: {quantity}")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate price based on order type.

    Args:
        price: Order price (required for LIMIT orders)
        order_type: The order type to check price requirement

    Returns:
        Validated price or None for MARKET orders

    Raises:
        ValidationError: If price is missing for LIMIT or invalid
    """
    if order_type in ("LIMIT", "STOP_MARKET"):
        if price is None:
            msg = f"Price is required for {order_type} orders."
            logger.error(msg)
            raise ValidationError(msg)
        if price <= 0:
            msg = f"Invalid price '{price}'. Price must be greater than 0."
            logger.error(msg)
            raise ValidationError(msg)
        logger.debug(f"Price validated: {price}")
        return price

    # MARKET order — price not needed
    if price is not None:
        logger.warning("Price was provided for a MARKET order and will be ignored.")
    return None


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate stop price for STOP_MARKET orders.

    Args:
        stop_price: Stop trigger price
        order_type: Must be STOP_MARKET for this to be required

    Returns:
        Validated stop price or None

    Raises:
        ValidationError: If stop price missing or invalid for STOP_MARKET
    """
    if order_type == "STOP_MARKET":
        if stop_price is None:
            msg = "Stop price (--stop-price) is required for STOP_MARKET orders."
            logger.error(msg)
            raise ValidationError(msg)
        if stop_price <= 0:
            msg = f"Invalid stop price '{stop_price}'. Stop price must be greater than 0."
            logger.error(msg)
            raise ValidationError(msg)
        logger.debug(f"Stop price validated: {stop_price}")
        return stop_price
    return None


def validate_all_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Run all validations and return a clean dictionary of validated inputs.

    Args:
        symbol: Trading pair symbol
        side: BUY or SELL
        order_type: MARKET, LIMIT, or STOP_MARKET
        quantity: Order quantity
        price: Limit price (required for LIMIT/STOP_MARKET)
        stop_price: Stop trigger price (required for STOP_MARKET)

    Returns:
        Dictionary with all validated values

    Raises:
        ValidationError: On any validation failure
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": None,
        "stop_price": None,
    }

    validated["order_type"] = validated["order_type"]  # already set
    validated["price"] = validate_price(price, validated["order_type"])
    validated["stop_price"] = validate_stop_price(stop_price, validated["order_type"])

    logger.info(f"All inputs validated successfully for {validated['symbol']} {validated['side']} {validated['order_type']}")
    return validated
