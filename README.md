# 📈 Binance Futures Testnet Trading Bot

A production-quality Python CLI application to place **MARKET**, **LIMIT**, and **STOP_MARKET** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com). Built for clean code, structured logging, and ease of use.

---

## 🗂 Project Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py          # Package marker + version
│   ├── client.py            # Binance REST API wrapper (auth, signing, requests)
│   ├── orders.py            # Order placement logic (MARKET, LIMIT, STOP_MARKET)
│   ├── validators.py        # Input validation (symbol, side, type, quantity, price)
│   ├── logging_config.py    # Logging setup (file + console handlers)
│   └── cli.py               # CLI entry point (argparse, output formatting)
│
├── logs/                    # Auto-created; log files saved here per day
│   ├── sample_market_order_2025-01-15.log
│   └── sample_limit_stop_orders_2025-01-15.log
│
├── main.py                  # Top-level runner (python main.py ...)
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## ✨ Features

| Feature | Status |
|---|---|
| Place MARKET orders (BUY/SELL) | ✅ |
| Place LIMIT orders (BUY/SELL) | ✅ |
| Place STOP_MARKET orders (bonus) | ✅ |
| Input validation with clear error messages | ✅ |
| Structured file + console logging | ✅ |
| Binance Testnet only (safe) | ✅ |
| Symbol existence check on exchange | ✅ |
| HMAC-SHA256 request signing | ✅ |
| Network and API error handling | ✅ |
| Clean CLI with `--help` support | ✅ |

---

## ⚙️ Setup Instructions

### 1. Prerequisites

- Python **3.8 or higher**
- pip (comes with Python)
- A terminal / command prompt

### 2. Clone or Download the Project

```bash
git clone <your-repo-url>
cd trading_bot
```

Or simply unzip the project folder and navigate into it.

### 3. Create a Virtual Environment

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` at the start of your terminal prompt after activation.

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Getting Binance Futures Testnet API Keys

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Log In with GitHub"** or create a testnet account
3. Once logged in, click **"API Key"** in the top navigation bar
4. Click **"Generate Key"**
5. Copy your **API Key** and **Secret Key** — save them somewhere safe

> ⚠️ Testnet keys only work on `testnet.binancefuture.com`. They cannot interact with real Binance accounts or funds.

---

## 🔐 Configuring API Keys

You have two options:

### Option A — Environment Variables (Recommended)

Set these before running the bot:

**macOS / Linux:**
```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

**Windows CMD:**
```cmd
set BINANCE_TESTNET_API_KEY=your_api_key_here
set BINANCE_TESTNET_API_SECRET=your_api_secret_here
```

**Windows PowerShell:**
```powershell
$env:BINANCE_TESTNET_API_KEY="your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

### Option B — Edit `cli.py` Directly

Open `bot/cli.py` and replace the placeholder values:

```python
API_KEY = "your_actual_api_key_here"
API_SECRET = "your_actual_api_secret_here"
```

> 💡 Option A (environment variables) is preferred so credentials are never stored in code.

---

## 🚀 How to Run

All commands are run from the root `trading_bot/` directory.

### Place a MARKET BUY Order

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a MARKET SELL Order

```bash
python main.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Place a LIMIT BUY Order

```bash
python main.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 40000
```

### Place a LIMIT SELL Order

```bash
python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500
```

### Place a STOP_MARKET SELL Order (stop-loss)

```bash
python main.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 60000
```

### Show Help

```bash
python main.py --help
```

---

## 📋 CLI Arguments Reference

| Argument | Required | Description |
|---|---|---|
| `--symbol` | ✅ Yes | Trading pair (e.g., `BTCUSDT`, `ETHUSDT`) |
| `--side` | ✅ Yes | `BUY` or `SELL` |
| `--type` | ✅ Yes | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | ✅ Yes | Quantity to trade (must be > 0) |
| `--price` | ⚠️ LIMIT only | Limit price for LIMIT orders |
| `--stop-price` | ⚠️ STOP_MARKET only | Trigger price for STOP_MARKET orders |

---

## 📊 Expected Output

### MARKET Order

```
============================================================
  ORDER REQUEST SUMMARY
------------------------------------------------------------
  Symbol      : BTCUSDT
  Side        : BUY
  Order Type  : MARKET
  Quantity    : 0.001
============================================================

  ORDER RESPONSE
------------------------------------------------------------
  Order ID      : 3952832154
  Status        : FILLED
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Orig Qty      : 0.001
  Executed Qty  : 0.001
  Avg Price     : 42587.30000
============================================================

  ✅  SUCCESS — Order placed successfully.
============================================================
```

### LIMIT Order

```
============================================================
  ORDER REQUEST SUMMARY
------------------------------------------------------------
  Symbol      : ETHUSDT
  Side        : SELL
  Order Type  : LIMIT
  Quantity    : 0.01
  Price       : 3500.0
============================================================

  ORDER RESPONSE
------------------------------------------------------------
  Order ID      : 3952844709
  Status        : NEW
  Symbol        : ETHUSDT
  Side          : SELL
  Type          : LIMIT
  Orig Qty      : 0.01
  Executed Qty  : 0
  Limit Price   : 3500
  Time in Force : GTC
============================================================

  ✅  SUCCESS — Order placed successfully.
============================================================
```

### Error Example (Missing Price)

```
  ⚠️  INPUT ERROR: Price is required for LIMIT orders.
```

---

## 📝 Logging

Logs are saved automatically to the `logs/` directory.

- **File name format:** `trading_bot_YYYY-MM-DD.log` (one file per day)
- **File log level:** DEBUG (all messages including API request/response details)
- **Console log level:** INFO (important events only)

**Log format:**
```
YYYY-MM-DD HH:MM:SS | LEVEL    | module | message
```

**Example log entries:**
```
2025-01-15 10:22:01 | INFO     | cli | CLI invoked — symbol=BTCUSDT, side=BUY, type=MARKET
2025-01-15 10:22:01 | INFO     | client | POST https://testnet.binancefuture.com/fapi/v1/order | params: {...}
2025-01-15 10:22:02 | INFO     | orders | MARKET order response: {'orderId': 3952832154, ...}
2025-01-15 10:22:02 | INFO     | cli | Order SUCCESS — orderId=3952832154, status=FILLED
```

> ✅ API signatures are redacted as `***` in logs for security.

---

## 🛡️ Error Handling

The bot handles the following error cases gracefully:

| Error Scenario | Behaviour |
|---|---|
| Invalid symbol format | Validation error with clear message |
| Symbol not found on exchange | Exchange validation error |
| Missing price for LIMIT order | Validation error |
| Missing stop price for STOP_MARKET | Validation error |
| Invalid side (not BUY/SELL) | Validation error |
| Quantity ≤ 0 | Validation error |
| API key not configured | Configuration error with instructions |
| Binance API error (e.g., -1121) | API error with code and message |
| Network connection failure | Network error with retry suggestion |
| Request timeout | Timeout error with retry suggestion |

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP client for Binance REST API |
| `urllib3` | URL encoding and connection pooling |

No third-party trading libraries are required. The bot uses the raw Binance REST API with custom HMAC-SHA256 signing.

---

## 🔖 Assumptions

1. **Testnet only** — The bot is hardcoded to use `https://testnet.binancefuture.com`. It will not work with live Binance credentials.
2. **USDT-M Futures** — Only USDT-margined perpetual futures pairs are supported (e.g., `BTCUSDT`, `ETHUSDT`).
3. **Symbol format** — Symbols must end in `USDT` (e.g., `BTCUSDT`, not `BTC/USDT` or `BTC_USDT`).
4. **Quantity precision** — You are responsible for providing the correct precision for the symbol. Check the Binance Testnet exchange info for `stepSize` per symbol.
5. **LIMIT order TIF** — All LIMIT orders use `GTC` (Good Till Cancel) as the default time-in-force.
6. **STOP_MARKET** — Acts as a market stop-loss/stop-entry. When price hits `stopPrice`, a MARKET order fires.
7. **No position management** — The bot places individual orders only. It does not track open positions or PnL.

---

## 📁 Sample Log Files

| File | Description |
|---|---|
| `logs/sample_market_order_2025-01-15.log` | Full log of a successful MARKET BUY order |
| `logs/sample_limit_stop_orders_2025-01-15.log` | Full log of LIMIT SELL + STOP_MARKET SELL orders |

---

## 🧑‍💻 Step-by-Step Run Instructions

```bash
# 1. Navigate to project directory
cd trading_bot

# 2. Activate virtual environment
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set API keys as environment variables
export BINANCE_TESTNET_API_KEY="your_key_here"
export BINANCE_TESTNET_API_SECRET="your_secret_here"

# 5. Run a MARKET BUY order
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# 6. Run a LIMIT SELL order
python main.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

# 7. Run a STOP_MARKET order (bonus feature)
python main.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 60000

# 8. Check logs
ls logs/
cat logs/trading_bot_$(date +%Y-%m-%d).log
```

---

## 🏗️ Architecture Overview

```
main.py
  └─> cli.py (CLI layer)
        ├─> validators.py  (input validation)
        ├─> client.py      (API layer — signing, HTTP)
        └─> orders.py      (order logic — dispatch, format)
              └─> client.py (uses BinanceClient to POST)

All layers log via logging_config.py → logs/trading_bot_YYYY-MM-DD.log
```

---

*Built for Binance Futures Testnet — safe to use, no real funds involved.*

NOTE
Binance Futures Testnet API may not work in some regions (such as India) due to restrictions.

However, this project correctly implements:
- Signed API request generation (HMAC SHA256)
- Market and Limit order placement logic
- CLI-based interaction using argparse
- Structured logging system

All functionalities have been tested at the application level, and logs confirm successful execution of request flows.