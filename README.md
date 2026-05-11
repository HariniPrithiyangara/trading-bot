# Binance Futures Testnet Trading Bot

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Binance](https://img.shields.io/badge/Binance-Futures%20Testnet-yellow?logo=binance&logoColor=black)
![Typer](https://img.shields.io/badge/CLI-Typer-00C7B7)
![Rich](https://img.shields.io/badge/UI-Rich-purple)
![License](https://img.shields.io/badge/License-MIT-green)

**A clean, production-style Python CLI application for placing MARKET and LIMIT orders on the Binance Futures Testnet (USDT-M).**

Built as part of the Primetrade.ai Python Developer internship application task.

</div>

---

## Features

| Feature | Details |
|---|---|
| **MARKET Orders** | Executes instantly at the best available price |
| **LIMIT Orders** | Places an order at your specified price (GTC) |
| **BUY / SELL Support** | Both sides supported for all order types |
| **Input Validation** | Strict validation with clear, actionable error messages |
| **Rich CLI Output** | Beautiful formatted tables and panels via `Rich` |
| **Request Summary** | Prints a pre-flight summary before every API call |
| **Production Logging** | `RotatingFileHandler` — 5 MB max, 3 backups, timestamped |
| **Error Handling** | Catches API errors, network failures, and invalid input gracefully |
| **Secure Credentials** | API keys loaded from `.env`, never hardcoded |

---

## Tech Stack

| Library | Purpose |
|---|---|
| [`python-binance`](https://python-binance.readthedocs.io/) | Official Binance API wrapper |
| [`typer`](https://typer.tiangolo.com/) | Modern CLI framework with auto-generated help |
| [`rich`](https://rich.readthedocs.io/) | Beautiful terminal output (tables, panels, colours) |
| [`python-dotenv`](https://pypi.org/project/python-dotenv/) | Secure `.env` credential loading |

---

## Project Structure

```text
trading_bot/
├── bot/
│   ├── __init__.py           # Package marker
│   ├── client.py             # Binance Futures Testnet client wrapper
│   ├── orders.py             # Order placement and status polling logic
│   ├── validators.py         # Pure input validation (no side-effects)
│   └── logging_config.py     # RotatingFileHandler logger setup
├── logs/
│   └── bot_activity.log      # Auto-generated on first run
├── cli.py                    # Main CLI entry point (Typer)
├── .env.example              # Environment variable template
├── .gitignore                # Excludes .env, venv, logs, __pycache__
├── requirements.txt          # Python dependencies
└── README.md
```

---

## Setup Instructions

### 1. Prerequisites

- Python **3.8+** installed
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account with API credentials

### 2. Clone the Repository

```bash
git clone https://github.com/HariniPrithiyangara/trading-bot.git
cd trading-bot
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Copy the example file and add your Binance Futures **Testnet** API credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> **Security Note:** The `.env` file is listed in `.gitignore` and will never be committed to version control.

---

## Example Commands

### View Help Menu

```bash
python cli.py --help
```

```
Usage: cli.py [OPTIONS] COMMAND [ARGS]...

  Binance Futures Testnet Trading Bot -- USDT-M

Commands:
  market  Place a MARKET order on Binance Futures Testnet.
  limit   Place a LIMIT order on Binance Futures Testnet.
```

---

### Place a MARKET Order

Executes immediately at the best available market price.

```bash
python cli.py market BTCUSDT BUY 0.001
```

**Expected Output:**

```
+-- Order Request ---+
| Type    :  MARKET  |
| Symbol  :  BTCUSDT |
| Side    :  BUY     |
| Quantity:  0.001   |
+--------------------+

+--------------------------------------------+
| SUCCESS: Market Order placed successfully. |
+--------------------------------------------+

                   Market Order
+-------------------------------------------------+
| Field         | Value                           |
|---------------+---------------------------------|
| orderId       | 13129178016                     |
| symbol        | BTCUSDT                         |
| status        | FILLED                          |
| type          | MARKET                          |
| side          | BUY                             |
| price         | 0.00                            |
| origQty       | 0.0010                          |
| executedQty   | 0.0010                          |
| avgPrice      | 80894.400000                    |
| clientOrderId | x-Cb7ytekJ60714eeeb3cee423770879|
+-------------------------------------------------+
```

---

### Place a LIMIT Order

Executes only when the market reaches your specified price. Placed as GTC (Good Till Cancelled).

```bash
python cli.py limit BTCUSDT SELL 0.001 100000
```

**Expected Output:**

```
+--- Order Request ---+
| Type    :  LIMIT    |
| Symbol  :  BTCUSDT  |
| Side    :  SELL     |
| Quantity:  0.001    |
| Price   :  100000.0 |
+---------------------+

+-------------------------------------------+
| SUCCESS: Limit Order placed successfully. |
+-------------------------------------------+

                  Limit Order
+---------------------------------------------------+
| Field         | Value                             |
|---------------+-----------------------------------|
| orderId       | 13129178846                       |
| symbol        | BTCUSDT                           |
| status        | NEW                               |
| type          | LIMIT                             |
| side          | SELL                              |
| price         | 100000.00                         |
| origQty       | 0.0010                            |
| executedQty   | 0.0000                            |
| avgPrice      | 0.00                              |
| clientOrderId | x-Cb7ytekJb4ce2caf3f24d72440e2b   |
+---------------------------------------------------+
```

---

## Validation & Error Handling

The bot validates all inputs **before** making any API call.

| Scenario | Example Command | Error Shown |
|---|---|---|
| Invalid symbol | `python cli.py market BTCUSD BUY 0.001` | `Symbol 'BTCUSD' is not supported. Must end with 'USDT'.` |
| Invalid side | `python cli.py market BTCUSDT HOLD 0.001` | `Invalid side 'HOLD'. Must be one of: BUY, SELL.` |
| Zero quantity | `python cli.py market BTCUSDT BUY 0` | `Quantity must be greater than 0.` |
| Missing price | `python cli.py limit BTCUSDT SELL 0.001` | `LIMIT orders require a --price argument.` |
| API rejection | Price below exchange minimum | `Binance API Error (-4024): Limit price can't be lower than X.` |

All errors return **exit code 1**, making the bot compatible with scripts and CI pipelines.

---

## Logging

All activity is logged to `logs/bot_activity.log` automatically.

**Log format:**
```
2026-05-11 14:57:35 INFO     ORDER REQUEST: MARKET BUY 0.001 BTCUSDT
2026-05-11 14:57:37 INFO     ORDER STATUS UPDATED: ID 13129168229, Status: FILLED, AvgPrice: 80899.100000
2026-05-11 14:57:37 INFO     ORDER FINAL: id=13129168229 status=FILLED executedQty=0.0010 avgPrice=80899.100000
2026-05-11 14:57:45 INFO     ORDER REQUEST: MARKET SELL 0.001 BTCUSDT
2026-05-11 14:57:47 INFO     ORDER FINAL: id=13129168745 status=FILLED executedQty=0.0010 avgPrice=80899.000000
```

**Log rotation:** Maximum 5 MB per file, 3 backup files kept automatically (via `RotatingFileHandler`).

---

## Assumptions

1. All trading is on the **USDT-M Futures Testnet** (`https://testnet.binancefuture.com`).
2. Symbol validation enforces the `USDT` suffix, which covers the full USDT-M Futures market.
3. LIMIT orders are placed as **GTC** (Good Till Cancelled) — the standard default for Futures.
4. The testnet account has sufficient margin balance to execute the requested order size.
5. For MARKET orders, the bot polls the order status for up to **3 retries at 1.5-second intervals** to confirm the `FILLED` status and retrieve `avgPrice`. If the order is not confirmed within retries, the initial response is returned gracefully.

---

## Architecture Overview

```
cli.py  (Entry Point)
   │
   ├── validators.py   → Input sanitisation (pure functions, no I/O)
   │
   ├── orders.py       → Order logic + status polling
   │       └── client.py   → Authenticated Binance Futures client
   │
   └── logging_config.py  → Shared RotatingFileHandler logger
```

---

## License

MIT License — free to use, modify, and distribute.

---

<div align="center">
Built with Python, Typer, and Rich &mdash; Primetrade.ai Internship Task 2026
</div>
