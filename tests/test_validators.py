"""Unit tests for bot.validators — run with: python -m pytest tests/"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.validators import validate_order_input, ValidationError


def test_valid_market_order():
    result = validate_order_input("btcusdt", "buy", "market", "0.01")
    assert result == {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 0.01,
    }


def test_valid_limit_order():
    result = validate_order_input("ETHUSDT", "SELL", "LIMIT", "1.5", price="3000")
    assert result["price"] == 3000.0
    assert result["order_type"] == "LIMIT"


def test_limit_order_missing_price_raises():
    with pytest.raises(ValidationError):
        validate_order_input("BTCUSDT", "BUY", "LIMIT", "0.01")


def test_invalid_side_raises():
    with pytest.raises(ValidationError):
        validate_order_input("BTCUSDT", "HOLD", "MARKET", "0.01")


def test_invalid_symbol_raises():
    with pytest.raises(ValidationError):
        validate_order_input("BT!", "BUY", "MARKET", "0.01")


def test_negative_quantity_raises():
    with pytest.raises(ValidationError):
        validate_order_input("BTCUSDT", "BUY", "MARKET", "-1")


def test_zero_quantity_raises():
    with pytest.raises(ValidationError):
        validate_order_input("BTCUSDT", "BUY", "MARKET", "0")


def test_non_numeric_quantity_raises():
    with pytest.raises(ValidationError):
        validate_order_input("BTCUSDT", "BUY", "MARKET", "abc")


def test_stop_limit_requires_stop_price():
    with pytest.raises(ValidationError):
        validate_order_input("BTCUSDT", "BUY", "STOP_LIMIT", "0.01", price="61000")


def test_stop_limit_valid():
    result = validate_order_input(
        "BTCUSDT", "BUY", "STOP_LIMIT", "0.01", price="61000", stop_price="60900"
    )
    assert result["stop_price"] == 60900.0
