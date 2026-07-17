# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI application for placing MARKET, LIMIT, and
STOP_LIMIT orders on the Binance USDT-M Futures Testnet.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py           # Binance Futures Testnet API client wrapper
    orders.py           # order validation + placement orchestration
    validators.py       # standalone input validation (unit tested)
    logging_config.py   # rotating file + console logging setup
  tests/
    test_validators.py  # unit tests for input validation
  cli.py                 # CLI entry point (argparse)
  logs/                  # bot.log written here at runtime (gitignored)
  requirements.txt
  .env.example
  README.md
```

**Layering:**
- `validators.py` — pure functions, no I/O, fully unit testable
- `client.py` — talks to Binance, logs every request/response/error
- `orders.py` — glues validation + client together, returns a clean `OrderResult`
- `cli.py` — argument parsing and console output only

## Setup

### 1. Create a Binance Futures Testnet account
1. Go to https://testnet.binancefuture.com
2. Log in with a GitHub account (this is how the testnet handles auth)
3. Once logged in, go to **API Key** management and generate an API key + secret
4. Testnet accounts start with fake USDT balance for practice trading

### 2. Install dependencies

```bash
cd trading_bot
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure API credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your testnet keys:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

The bot loads these via `python-dotenv` — never hard-code keys in source.

## How to Run

### Market order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Market order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000
```

### Limit order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### Bonus: Stop-Limit order
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 \
  --price 61000 --stop-price 60900
```

### Example output
```
--- Order Request Summary ---
  symbol      : BTCUSDT
  side        : BUY
  order_type  : MARKET
  quantity    : 0.01
------------------------------

--- Order Response ---
  orderId     : 3487219034
  status      : FILLED
  executedQty : 0.01
  avgPrice    : 61234.50
-----------------------

[SUCCESS] Order placed successfully.
```

Invalid input is caught before any API call is made, e.g.:
```
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01
[FAILED] price is required for LIMIT orders.
```

## Logging

Every request, response, and error is logged to `logs/bot.log` (rotating,
5 x 2 MB backups) and a concise version is echoed to the console. Log
format:

```
2026-07-17 10:15:02 | INFO  | trading_bot | Validated order request: {...}
2026-07-17 10:15:02 | INFO  | trading_bot | Submitting order request: {...}
2026-07-17 10:15:03 | INFO  | trading_bot | Order response: {...}
```

The `logs/` directory is created automatically on first run.

**Deliverable log files:** after running one MARKET order and one LIMIT
order against your own testnet keys, copy the relevant lines from
`logs/bot.log` (or the whole file) into the submission as evidence, e.g.
`logs/market_order_sample.log` and `logs/limit_order_sample.log`.

## Running Tests

```bash
python -m pytest tests/ -v
```

Covers symbol/side/order-type/quantity/price validation, including the
required-price-for-LIMIT and required-stop-price-for-STOP_LIMIT rules.

## Assumptions

- Only USDT-M Futures Testnet is targeted (not Spot Testnet, not Coin-M).
- `STOP_LIMIT` in this CLI maps to Binance Futures' `STOP` order type
  (price + stopPrice + timeInForce=GTC), offered as the bonus third order type.
- Quantity/price precision (tick size, lot size) is left to Binance's own
  validation — the bot performs type/sign validation only, not exchange-info
  precision rounding, to keep scope within the task's time budget.
- Default `timeInForce` for LIMIT/STOP_LIMIT orders is `GTC` (Good-Til-Cancelled).
- API keys are read from environment variables / `.env`, never from CLI args,
  to avoid leaking secrets into shell history or process lists.
- The bot assumes a Futures account already has testnet USDT balance funded
  (Binance testnet UI provides a faucet button for this).

## Error Handling Covered

- Missing/invalid CLI arguments (argparse-level)
- Missing/invalid symbol, side, order type, quantity, price (validators.py)
- Missing API credentials at startup
- Binance API rejections (bad symbol, insufficient balance, etc.)
- Network/connection failures
- All exceptions are logged with context and surfaced to the user as a
  clear `[FAILED] ...` message — the CLI never crashes with a raw traceback.
