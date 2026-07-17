#!/usr/bin/env python3
"""
CLI entry point for the Simplified Trading Bot (Binance Futures Testnet).

Examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 \
        --price 61000 --stop-price 60900
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.logging_config import setup_logger
from bot.client import BinanceFuturesTestnetClient, BinanceClientError
from bot.orders import place_order

logger = setup_logger()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Place MARKET / LIMIT / STOP_LIMIT orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
                         help="Order side")
    parser.add_argument("--type", dest="order_type", required=True,
                         choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
                         help="Order type")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None,
                         help="Limit price (required for LIMIT / STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, default=None,
                         help="Stop trigger price (required for STOP_LIMIT)")
    return parser.parse_args()


def print_summary(request: dict):
    print("\n--- Order Request Summary ---")
    for key, value in request.items():
        print(f"  {key:12}: {value}")
    print("------------------------------")


def print_response(response: dict):
    print("\n--- Order Response ---")
    print(f"  orderId     : {response.get('orderId')}")
    print(f"  status      : {response.get('status')}")
    print(f"  executedQty : {response.get('executedQty')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"  avgPrice    : {avg_price}")
    print("-----------------------")


def main():
    load_dotenv()
    args = parse_args()

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    try:
        client = BinanceFuturesTestnetClient(api_key, api_secret)
    except BinanceClientError as exc:
        logger.error("Startup failure: %s", exc)
        print(f"\n[FAILED] Could not start client: {exc}")
        sys.exit(1)

    result = place_order(
        client=client,
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
    )

    print_summary(result.request)

    if result.success:
        print_response(result.response)
        print("\n[SUCCESS] Order placed successfully.\n")
    else:
        print(f"\n[FAILED] {result.error}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
