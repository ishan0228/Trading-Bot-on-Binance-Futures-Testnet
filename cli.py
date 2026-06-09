#!/usr/bin/env python3
"""
cli.py – Command-line interface for the Binance Futures trading bot.

Usage examples
--------------
# Market BUY
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit SELL
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 75000

# Stop-Limit BUY (bonus order type)
python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 \\
              --price 71000 --stop-price 70500

Credentials are read from environment variables:
    BINANCE_API_KEY
    BINANCE_API_SECRET

Or from a .env file in the working directory (python-dotenv, if installed).
"""

import argparse
import os
import sys

# ── Optional .env support ────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed – rely on real env vars

from bot.logging_config import setup_logging, get_logger
from bot.client import BinanceClient, BinanceClientError
from bot.orders import place_order

setup_logging()
logger = get_logger(__name__)


# ── Argument parser ──────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 75000

  # Stop-Limit (bonus)
  python cli.py --symbol BTCUSDT --side BUY --type STOP \\
                --quantity 0.001 --price 71000 --stop-price 70500
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        help="Order type: MARKET | LIMIT | STOP | STOP_MARKET | TAKE_PROFIT | TAKE_PROFIT_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (base asset units)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price (required for LIMIT / STOP / TAKE_PROFIT)",
    )
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        default=None,
        help="Trigger / stop price (required for STOP* / TAKE_PROFIT* order types)",
    )
    parser.add_argument(
        "--tif",
        dest="time_in_force",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for limit orders (default: GTC)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (overrides BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (overrides BINANCE_API_SECRET env var)",
    )

    return parser


# ── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── Resolve credentials ──────────────────────────────────────────────────
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        parser.error(
            "API credentials are required.\n"
            "Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables, "
            "or pass --api-key / --api-secret flags."
        )

    logger.info(
        "CLI invoked: symbol=%s side=%s type=%s qty=%s price=%s stop_price=%s",
        args.symbol,
        args.side,
        args.order_type,
        args.quantity,
        args.price,
        args.stop_price,
    )

    # ── Build client ─────────────────────────────────────────────────────────
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    # ── Place order ──────────────────────────────────────────────────────────
    try:
        place_order(
            client=client,
            symbol=args.symbol,
            side=args.side.upper(),
            order_type=args.order_type.upper(),
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
            time_in_force=args.time_in_force,
        )
    except ValueError as exc:
        # Validation error – user-facing message, no stack trace needed
        print(f"\n  ✗ Validation error: {exc}\n", file=sys.stderr)
        logger.error("Validation error: %s", exc)
        sys.exit(1)
    except BinanceClientError as exc:
        # Already logged and printed inside place_order()
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nAborted.", file=sys.stderr)
        sys.exit(130)
    except Exception as exc:
        print(f"\n  ✗ Unexpected error: {exc}\n", file=sys.stderr)
        logger.exception("Unexpected error in main")
        sys.exit(3)


if __name__ == "__main__":
    main()
