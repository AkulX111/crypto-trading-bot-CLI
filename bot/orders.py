"""
Order placement logic for Binance Futures Testnet.
Supports MARKET, LIMIT, and STOP_MARKET (bonus) orders.
"""

from typing import Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger

logger = setup_logger("orders")

ORDER_ENDPOINT = "/fapi/v1/order"


class OrderResult:
    """Structured result from a placed order."""

    def __init__(self, raw: dict):
        self.raw = raw
        self.order_id: int = raw.get("orderId", 0)
        self.symbol: str = raw.get("symbol", "")
        self.status: str = raw.get("status", "UNKNOWN")
        self.side: str = raw.get("side", "")
        self.order_type: str = raw.get("type", "")
        self.orig_qty: str = raw.get("origQty", "0")
        self.executed_qty: str = raw.get("executedQty", "0")
        self.avg_price: str = raw.get("avgPrice", "0")
        self.price: str = raw.get("price", "0")
        self.stop_price: str = raw.get("stopPrice", "0")
        self.time_in_force: str = raw.get("timeInForce", "")
        self.update_time: int = raw.get("updateTime", 0)

    def is_success(self) -> bool:
        return self.status in ("NEW", "FILLED", "PARTIALLY_FILLED")


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> OrderResult:
    """
    Place a MARKET order on Binance Futures Testnet.

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair (e.g., BTCUSDT)
        side: BUY or SELL
        quantity: Order quantity

    Returns:
        OrderResult with the API response

    Raises:
        BinanceAPIError: On Binance API errors
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }

    logger.info(
        f"Placing MARKET order — symbol={symbol}, side={side}, quantity={quantity}"
    )

    raw_response = client.post(ORDER_ENDPOINT, params)
    logger.info(f"MARKET order response: {raw_response}")

    result = OrderResult(raw_response)
    return result


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> OrderResult:
    """
    Place a LIMIT order on Binance Futures Testnet.

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair (e.g., BTCUSDT)
        side: BUY or SELL
        quantity: Order quantity
        price: Limit price
        time_in_force: GTC (Good Till Cancel) by default

    Returns:
        OrderResult with the API response

    Raises:
        BinanceAPIError: On Binance API errors
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }

    logger.info(
        f"Placing LIMIT order — symbol={symbol}, side={side}, "
        f"quantity={quantity}, price={price}, TIF={time_in_force}"
    )

    raw_response = client.post(ORDER_ENDPOINT, params)
    logger.info(f"LIMIT order response: {raw_response}")

    result = OrderResult(raw_response)
    return result


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> OrderResult:
    """
    Place a STOP_MARKET order on Binance Futures Testnet.
    This is the bonus feature — acts as a stop-loss trigger order.

    When the market price reaches stop_price, a MARKET order is triggered.

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair (e.g., BTCUSDT)
        side: BUY or SELL
        quantity: Order quantity
        stop_price: Trigger price for the stop order

    Returns:
        OrderResult with the API response

    Raises:
        BinanceAPIError: On Binance API errors
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price,
    }

    logger.info(
        f"Placing STOP_MARKET order — symbol={symbol}, side={side}, "
        f"quantity={quantity}, stopPrice={stop_price}"
    )

    raw_response = client.post(ORDER_ENDPOINT, params)
    logger.info(f"STOP_MARKET order response: {raw_response}")

    result = OrderResult(raw_response)
    return result


def dispatch_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> OrderResult:
    """
    Dispatch an order based on type. Central routing function.

    Args:
        client: Authenticated BinanceClient instance
        symbol: Trading pair
        side: BUY or SELL
        order_type: MARKET, LIMIT, or STOP_MARKET
        quantity: Order quantity
        price: Limit price (required for LIMIT)
        stop_price: Stop trigger price (required for STOP_MARKET)

    Returns:
        OrderResult from the placed order

    Raises:
        ValueError: If order_type is unrecognized
        BinanceAPIError: On Binance API errors
    """
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)

    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, price)

    elif order_type == "STOP_MARKET":
        return place_stop_market_order(client, symbol, side, quantity, stop_price)

    else:
        msg = f"Unsupported order type: {order_type}"
        logger.error(msg)
        raise ValueError(msg)
