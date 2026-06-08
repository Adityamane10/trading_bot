# Binance Futures Testnet Trading Bot

A CLI-based trading bot for Binance Futures Testnet (USDT-M) supporting **MARKET**, **LIMIT**, and **STOP** (stop-limit) orders.

## Setup

### 1. Install Python 3.10+

Download from [python.org](https://python.org) and ensure `python` is available in your terminal.

### 2. Install Dependencies

```bash
pip install requests>=2.28.0 typer>=0.12.0 rich>=13.0.0
```

### 3. Get Binance Futures Testnet Credentials

1. Register at [testnet.binancefuture.com](https://testnet.binancefuture.com/)
2. Generate an API key with Futures trading enabled
3. Disable IP restrictions (or whitelist your IP)

### 4. Create `config.json`

In the same directory as `cli.py`, create:

```json
{
  "api_key": "YOUR_API_KEY_HERE",
  "api_secret": "YOUR_API_SECRET_HERE",
  "symbol": "BTCUSDT",
  "side": "BUY",
  "type": "MARKET",
  "quantity": "0.001",
  "stop_price": ""
}
```

Or set environment variables (works without config file):

```powershell
$env:BINANCE_TESTNET_API_KEY = "your_key"
$env:BINANCE_TESTNET_API_SECRET = "your_secret"
```

## How to Run

All commands run from the `deliveries/` directory using the `cli.py` entry point from the trading bot repository.

### Interactive Menu

```bash
python cli.py
```

Choose from: guided order wizard, dashboard, or exit.

### Place a MARKET Order

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT Order

```bash
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 200000
```

### Place a STOP (Stop-Limit) Order

```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 --price 50000 --stop-price 49000
```

### Zero-Prompt Mode (using config.json)

```bash
python cli.py place-order --config config.json
```

## Sample Logs

### MARKET Order Log (`logs/market_order.log`)

```
2026-06-08 20:10:15 | INFO     | trading_bot | Placing BUY MARKET order: 0.001 BTCUSDT
2026-06-08 20:10:15 | INFO     | trading_bot | REQUEST  POST /fapi/v1/order params={'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.001', ...}
2026-06-08 20:10:16 | INFO     | trading_bot | RESPONSE POST /fapi/v1/order status=200 body={"orderId":14504269926,"symbol":"BTCUSDT","status":"NEW",...}
2026-06-08 20:10:16 | INFO     | trading_bot | Order 14504269926 placed successfully (status=NEW).
```

### LIMIT Order Log (`logs/limit_order.log`)

```
2026-06-08 20:11:55 | INFO     | trading_bot | Placing SELL LIMIT order: 0.001 BTCUSDT @ 200000.0
2026-06-08 20:11:56 | INFO     | trading_bot | REQUEST  POST /fapi/v1/order params={'symbol': 'BTCUSDT', 'side': 'SELL', 'type': 'LIMIT', 'quantity': '0.001', 'price': '200000.0', ...}
2026-06-08 20:11:57 | INFO     | trading_bot | RESPONSE POST /fapi/v1/order status=200 body={"orderId":14504348703,"symbol":"BTCUSDT","status":"NEW","price":"200000.00",...}
2026-06-08 20:11:57 | INFO     | trading_bot | Order 14504348703 placed successfully (status=NEW).
```

## Assumptions

- The bot connects exclusively to **Binance Futures Testnet** (`testnet.binancefuture.com`) — not production.
- API keys must have **IP restrictions disabled** or the running machine's IP must be whitelisted.
- Minimum order notional is **50 USDT** (testnet requirement).
- Cross-margin mode is used by default (`positionSide: BOTH`).
- Quantities are in the **base asset** (e.g., BTC for BTCUSDT).
- The `STOP` order type corresponds to Binance's stop-limit, requiring both `stopPrice` and `price`.
- Network connectivity is required — the bot pings the API before each order.
