# Binance Futures Testnet Trading Bot

A clean, minimal Python CLI bot that places **Market**, **Limit**, and **Stop-Limit** orders on the [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client wrapper (HTTP + signing)
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Pure input validation helpers
│   └── logging_config.py  # Centralised rotating-file + console logging
├── cli.py                 # Argparse CLI entry point
├── logs/
│   └── trading_bot.log    # Auto-created on first run
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Clone / unzip the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Testnet credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com) and sign in with GitHub.
2. Go to **API Key** tab → click **Generate**.
3. Copy your **API Key** and **Secret Key**.

### 5. Set credentials

**Option A – Environment variables (recommended)**

```bash
export BINANCE_API_KEY="your_key_here"
export BINANCE_API_SECRET="your_secret_here"
```

**Option B – `.env` file** (requires `python-dotenv`, already in `requirements.txt`)

Create a file named `.env` in the project root:

```
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

**Option C – CLI flags**

```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET ...
```

---

## How to Run

### Market BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Market SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### Limit BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000
```

### Limit SELL (IOC)

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 75000 --tif IOC
```

### Stop-Limit BUY (bonus order type)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP \
              --quantity 0.001 --price 71000 --stop-price 70500
```

### All options

```
--symbol    / -s   Trading pair (e.g. BTCUSDT)           [required]
--side             BUY or SELL                            [required]
--type      / -t   MARKET | LIMIT | STOP | STOP_MARKET   [required]
             TAKE_PROFIT | TAKE_PROFIT_MARKET
--quantity  / -q   Base asset quantity                    [required]
--price     / -p   Limit price (required for LIMIT/STOP/TAKE_PROFIT)
--stop-price       Trigger price (required for STOP*/TAKE_PROFIT*)
--tif              GTC | IOC | FOK (default: GTC)
--api-key          Override BINANCE_API_KEY env var
--api-secret       Override BINANCE_API_SECRET env var
```

---

## Sample Output

```
────────────────────────────────────────────────────
  ORDER REQUEST
────────────────────────────────────────────────────
  symbol                 BTCUSDT
  side                   BUY
  type                   MARKET
  quantity               0.001
────────────────────────────────────────────────────

────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────
  orderId                4887341
  symbol                 BTCUSDT
  side                   BUY
  type                   MARKET
  status                 FILLED
  origQty                0.001
  executedQty            0.001
  avgPrice               67423.10
  price                  0
  timeInForce            GTC
  updateTime             1748762524490
────────────────────────────────────────────────────

  ✓ Order placed successfully  (status: FILLED)
```

---

## Logs

Logs are written to `logs/trading_bot.log` (auto-created).

- **File handler** – DEBUG level and above; rotates at 5 MB, keeps 3 backups.
- **Console (stderr)** – INFO level and above (keeps terminal output readable).

Log entries include: timestamp, level, module name, and message. Every API request and response body is recorded at DEBUG level; order placement events are recorded at INFO level; errors (validation, API, network) are recorded at ERROR level.

---

## Assumptions

1. The bot targets **USDT-M** perpetual futures on the testnet only.
   The base URL is hardcoded to `https://testnet.binancefuture.com`.
2. **Hedge mode is not used.** All orders use `positionSide=BOTH` (the default one-way mode).
3. Quantity precision is not enforced client-side; Binance returns a clear error if the value violates lot-size rules.
4. `python-dotenv` is optional – the bot works without it if env vars are set directly.

---

## Error Handling

| Error type | Behaviour |
|---|---|
| Invalid CLI input (bad side, missing price, etc.) | Printed to stderr, exit code 1 |
| Binance API error (e.g. insufficient margin) | Error code + message printed, exit code 2 |
| Network timeout | Exception message printed, exit code 3 |
| Network connection failure | Exception message printed, exit code 3 |
