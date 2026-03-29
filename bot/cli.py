"""
CLI entry point for the Binance Futures Testnet Trading Bot.
Parses user arguments, validates input, places orders, and prints results.
"""

import argparse
import os
import sys
from typing import Optional

import requests

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.orders import dispatch_order, OrderResult
from bot.validators import validate_all_inputs, ValidationError

logger = setup_logger("cli")

# ──────────────────────────────────────────────
# API KEY CONFIGURATION
# Replace these with your Binance Futures Testnet credentials.
# Get them from: https://testnet.binancefuture.com
# ──────────────────────────────────────────────
API_KEY = os.environ.get("BINANCE_TESTNET_API_KEY", "YOUR_TESTNET_API_KEY_HERE")
API_SECRET = os.environ.get("BINANCE_TESTNET_API_SECRET", "YOUR_TESTNET_API_SECRET_HERE")

SEPARATOR = "=" * 60


def print_separator(char: str = "=", width: int = 60) -> None:
    print(char * width)


def print_order_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> None:
    """Print a formatted order request summary to stdout."""
    print_separator()
    print("  ORDER REQUEST SUMMARY")
    print_separator("-", 60)
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Order Type  : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    if stop_price is not None:
        print(f"  Stop Price  : {stop_price}")
    print_separator()


def print_order_response(result: OrderResult) -> None:
    """Print a formatted order response to stdout."""
    print("\n  ORDER RESPONSE")
    print_separator("-", 60)
    print(f"  Order ID      : {result.order_id}")
    print(f"  Status        : {result.status}")
    print(f"  Symbol        : {result.symbol}")
    print(f"  Side          : {result.side}")
    print(f"  Type          : {result.order_type}")
    print(f"  Orig Qty      : {result.orig_qty}")
    print(f"  Executed Qty  : {result.executed_qty}")

    avg = result.avg_price
    if avg and avg != "0":
        print(f"  Avg Price     : {avg}")

    lim = result.price
    if lim and lim != "0":
        print(f"  Limit Price   : {lim}")

    stp = result.stop_price
    if stp and stp != "0":
        print(f"  Stop Price    : {stp}")

    if result.time_in_force:
        print(f"  Time in Force : {result.time_in_force}")

    print_separator()


def print_final_status(success: bool, message: str = "") -> None:
    """Print final SUCCESS or FAILURE message."""
    if success:
        print(f"\n  ✅  SUCCESS — Order placed successfully.")
    else:
        print(f"\n  ❌  FAILURE — {message}")
    print_separator()


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot — Place MARKET, LIMIT, and STOP_MARKET orders.",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  # Place a MARKET BUY order
  python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Place a LIMIT SELL order
  python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  # Place a STOP_MARKET SELL order (stop-loss)
  python main.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 60000
        """,
    )

    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)",
    )
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        help="Order quantity (must be > 0)",
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        dest="stop_price",
        help="Stop trigger price (required for STOP_MARKET orders)",
    )

    return parser


def run_cli(args: Optional[list] = None) -> int:
    """
    Main CLI execution function.

    Args:
        args: Optional list of CLI arguments (defaults to sys.argv)

    Returns:
        Exit code: 0 for success, 1 for failure
    """
    parser = build_parser()
    parsed = parser.parse_args(args)

    logger.info(
        f"CLI invoked — symbol={parsed.symbol}, side={parsed.side}, "
        f"type={parsed.order_type}, quantity={parsed.quantity}, "
        f"price={parsed.price}, stop_price={parsed.stop_price}"
    )

    # ── Step 1: Validate all inputs ──────────────────────────
    try:
        validated = validate_all_inputs(
            symbol=parsed.symbol,
            side=parsed.side,
            order_type=parsed.order_type,
            quantity=parsed.quantity,
            price=parsed.price,
            stop_price=parsed.stop_price,
        )
    except ValidationError as exc:
        logger.error(f"Validation failed: {exc}")
        print(f"\n  ⚠️  INPUT ERROR: {exc}\n")
        return 1

    # ── Step 2: Print request summary ────────────────────────
    print_order_request_summary(
        symbol=validated["symbol"],
        side=validated["side"],
        order_type=validated["order_type"],
        quantity=validated["quantity"],
        price=validated["price"],
        stop_price=validated["stop_price"],
    )

    # ── Step 3: Initialize API client ────────────────────────
    if API_KEY == "YOUR_TESTNET_API_KEY_HERE" or API_SECRET == "YOUR_TESTNET_API_SECRET_HERE":
        msg = (
            "API keys are not configured. "
            "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
            "as environment variables, or edit cli.py directly."
        )
        logger.error(msg)
        print(f"\n  ⚠️  CONFIGURATION ERROR: {msg}\n")
        return 1

    try:
        client = BinanceClient(api_key=API_KEY, api_secret=API_SECRET)
    except ValueError as exc:
        logger.error(f"Client initialization error: {exc}")
        print(f"\n  ⚠️  CONFIGURATION ERROR: {exc}\n")
        return 1

    # ── Step 4: Validate symbol on exchange ──────────────────
    symbol = validated["symbol"]
    if not client.validate_symbol_exists(symbol):
        msg = (
            f"Symbol '{symbol}' was not found on Binance Futures Testnet. "
            "Please verify the symbol and try again."
        )
        logger.error(msg)
        print(f"\n  ⚠️  SYMBOL ERROR: {msg}\n")
        return 1

    # ── Step 5: Place the order ───────────────────────────────
    try:
        result = dispatch_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
        )
    except BinanceAPIError as exc:
        logger.error(f"Binance API error while placing order: {exc}")
        print_final_status(False, str(exc))
        return 1
    except requests.exceptions.ConnectionError:
        msg = "Network connection failed. Please check your internet connection."
        logger.error(msg)
        print_final_status(False, msg)
        return 1
    except requests.exceptions.Timeout:
        msg = "Request timed out. Binance Testnet may be slow — try again."
        logger.error(msg)
        print_final_status(False, msg)
        return 1
    except Exception as exc:
        logger.exception(f"Unexpected error: {exc}")
        print_final_status(False, f"Unexpected error: {exc}")
        return 1

    # ── Step 6: Print response and final status ───────────────
    print_order_response(result)

    if result.is_success():
        logger.info(
            f"Order SUCCESS — orderId={result.order_id}, status={result.status}, "
            f"executedQty={result.executed_qty}"
        )
        print_final_status(True)
        return 0
    else:
        msg = f"Order status is '{result.status}' which is not a success state."
        logger.warning(msg)
        print_final_status(False, msg)
        return 1
