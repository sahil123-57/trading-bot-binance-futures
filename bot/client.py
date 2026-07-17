"""
Thin wrapper around the Binance Futures Testnet REST API.

Uses the `python-binance` library's Client, pointed at the USDT-M Futures
Testnet base URL. All requests/responses/errors are logged here so the
CLI layer stays free of API-specific concerns.
"""

import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException, BinanceOrderException

logger = logging.getLogger("trading_bot")

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised for any client-level failure (network, auth, API rejection)."""


class BinanceFuturesTestnetClient:
    """
    Wraps python-binance's Client for USDT-M Futures Testnet trading.
    Exposes a small, purpose-built surface: place_order, get_symbol_price,
    get_account_balance.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BinanceClientError(
                "API key and secret are required. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET (e.g. in a .env file or environment)."
            )
        try:
            # ping=False: skip python-binance's default spot-testnet ping on
            # init, since this bot only talks to the Futures Testnet API.
            self.client = Client(api_key, api_secret, testnet=True, ping=False)
            # Explicitly point FUTURES calls at the futures testnet host
            # (python-binance's testnet flag defaults to the spot testnet).
            self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
        except Exception as exc:
            logger.exception("Failed to initialize Binance client")
            raise BinanceClientError(f"Failed to initialize Binance client: {exc}") from exc

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float,
                     price: float = None, stop_price: float = None,
                     time_in_force: str = "GTC"):
        """
        Place an order on Binance USDT-M Futures Testnet.

        order_type: MARKET | LIMIT | STOP_LIMIT (mapped to Binance's STOP)
        Returns the raw order response dict from Binance on success.
        Raises BinanceClientError on any failure.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
        }

        if order_type == "MARKET":
            params["type"] = "MARKET"
        elif order_type == "LIMIT":
            params["type"] = "LIMIT"
            params["price"] = price
            params["timeInForce"] = time_in_force
        elif order_type == "STOP_LIMIT":
            # Binance Futures calls this order type "STOP"
            params["type"] = "STOP"
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = time_in_force
        else:
            raise BinanceClientError(f"Unsupported order type: {order_type}")

        logger.info("Submitting order request: %s", params)

        try:
            response = self.client.futures_create_order(**params)
            logger.info("Order response: %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API rejected the order: %s", exc)
            raise BinanceClientError(f"Binance API error: {exc}") from exc
        except BinanceRequestException as exc:
            logger.error("Malformed request sent to Binance: %s", exc)
            raise BinanceClientError(f"Request error: {exc}") from exc
        except Exception as exc:
            # Covers network failures (ConnectionError, Timeout, etc.)
            logger.exception("Network or unexpected error while placing order")
            raise BinanceClientError(f"Network or unexpected error: {exc}") from exc

    def get_symbol_price(self, symbol: str):
        try:
            logger.info("Fetching current price for %s", symbol)
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            logger.info("Price response: %s", ticker)
            return float(ticker["price"])
        except Exception as exc:
            logger.exception("Failed to fetch price for %s", symbol)
            raise BinanceClientError(f"Failed to fetch price: {exc}") from exc

    def get_account_balance(self):
        try:
            logger.info("Fetching futures account balance")
            balances = self.client.futures_account_balance()
            logger.info("Balance response: %s", balances)
            return balances
        except Exception as exc:
            logger.exception("Failed to fetch account balance")
            raise BinanceClientError(f"Failed to fetch balance: {exc}") from exc
