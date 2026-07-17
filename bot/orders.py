"""
Order placement orchestration: validates input, calls the API client,
and formats a consistent result object for the CLI layer to print.
"""

import logging
from bot.validators import validate_order_input, ValidationError
from bot.client import BinanceFuturesTestnetClient, BinanceClientError

logger = logging.getLogger("trading_bot")


class OrderResult:
    """Simple container for a completed order attempt."""

    def __init__(self, success: bool, request: dict, response: dict = None, error: str = None):
        self.success = success
        self.request = request
        self.response = response
        self.error = error


def place_order(client: BinanceFuturesTestnetClient, symbol, side, order_type,
                 quantity, price=None, stop_price=None) -> OrderResult:
    """
    Validate input, submit the order via the client, and return an
    OrderResult. Never raises — all failures are captured in the result
    so the CLI can decide how to present them.
    """
    try:
        clean = validate_order_input(
            symbol=symbol, side=side, order_type=order_type,
            quantity=quantity, price=price, stop_price=stop_price,
        )
    except ValidationError as exc:
        logger.warning("Input validation failed: %s", exc)
        return OrderResult(success=False, request=locals().get("clean", {}), error=str(exc))

    logger.info("Validated order request: %s", clean)

    try:
        response = client.place_order(
            symbol=clean["symbol"],
            side=clean["side"],
            order_type=clean["order_type"],
            quantity=clean["quantity"],
            price=clean.get("price"),
            stop_price=clean.get("stop_price"),
        )
        return OrderResult(success=True, request=clean, response=response)
    except BinanceClientError as exc:
        logger.error("Order placement failed: %s", exc)
        return OrderResult(success=False, request=clean, error=str(exc))
