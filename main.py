"""
main.py — Entry point for the Binance Futures Testnet Trading Bot.

Usage:
    python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500
    python main.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 60000
    python main.py --help
"""

import sys
from bot.cli import run_cli

if __name__ == "__main__":
    exit_code = run_cli()
    sys.exit(exit_code)
