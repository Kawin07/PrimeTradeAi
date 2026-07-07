# Binance Futures Testnet Trading Bot

A structured Python CLI application for placing orders on Binance Futures Testnet (USDT-M). Supports Market, Limit, and Stop-Market orders with comprehensive input validation, structured logging, and rich terminal output.

## Features

- **Order Types**: Market, Limit, and Stop-Market (bonus)
- **Order Sides**: BUY and SELL
- **Rich CLI Output**: Colored panels, tables, and status banners using [Rich](https://github.com/Textualize/rich)
- **Structured Logging**: Dual-output logging (DEBUG to file, INFO to console) with rotation
- **Input Validation**: Per-field validation with clear error messages
- **Error Handling**: Custom exception hierarchy with user-friendly error display
- **Direct REST API**: Uses `requests` with HMAC-SHA256 signing (no third-party wrapper)

## Architecture

```
                ┌──────────┐
                │  cli.py  │  ← User-facing CLI (Click + Rich)
                └────┬─────┘
                     │
              ┌──────┴──────┐
              │  orders.py  │  ← Business logic & orchestration
              └──────┬──────┘
                     │
          ┌──────────┼──────────┐
          │          │          │
   ┌──────┴───┐ ┌───┴──────┐ ┌┴──────────────┐
   │ client.py│ │validators│ │logging_config  │
   └──────────┘ └──────────┘ └───────────────┘
```

| Module | Responsibility |
|--------|---------------|
| `cli.py` | CLI argument parsing (Click) and formatted output (Rich) |
| `bot/orders.py` | Order orchestration — validation, param building, response parsing |
| `bot/client.py` | Low-level Binance REST client with HMAC-SHA256 signing |
| `bot/validators.py` | Input validation and normalization |
| `bot/logging_config.py` | Dual-handler logging configuration |
| `bot/exceptions.py` | Custom exception hierarchy |

## Prerequisites

- **Python 3.10+**
- **Binance Futures Testnet account** with API credentials
  - Register at: https://testnet.binancefuture.com

## Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd PrimtTradeAi
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv .venv

   # Windows
   .venv\Scripts\activate

   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API credentials**:
   ```bash
   # Copy the example env file
   cp .env.example .env    # (or copy manually on Windows)

   # Edit .env and add your Binance Testnet credentials
   BINANCE_TESTNET_API_KEY=your_actual_key
   BINANCE_TESTNET_API_SECRET=your_actual_secret
   ```

## Usage

### Test Connectivity
```bash
python cli.py ping
```

### Place a Market Order
```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order
```bash
python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 2500
```

### Place a Stop-Market Order (Bonus)
```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 60000
```

### Short-form Options
```bash
python cli.py order -s BTCUSDT -S BUY -t MARKET -q 0.001
```

### Enable Debug Logging (Console)
```bash
python cli.py --debug order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### View Help
```bash
python cli.py --help
python cli.py order --help
```

## Example Output

### Successful Market Order
```
┌─────────────────────────── Order Request ───────────────────────────┐
│                                                                     │
│  Symbol:      BTCUSDT                                               │
│  Side:        BUY                                                   │
│  Type:        MARKET                                                │
│  Quantity:    0.001                                                  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

                        Order Response
┏━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┓
┃ Field          ┃ Value                ┃
┡━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━┩
│ Order ID       │ 123456789            │
│ Symbol         │ BTCUSDT              │
│ Side           │ BUY                  │
│ Type           │ MARKET               │
│ Status         │ FILLED               │
│ Original Qty   │ 0.001                │
│ Executed Qty   │ 0.001                │
│ Avg Price      │ 65432.10             │
└────────────────┴──────────────────────┘

[OK] Order placed successfully!  (MARKET BUY 0.001 BTCUSDT)
```

### Validation Error
```
[FAIL] Validation Error: Price is required for LIMIT orders.
   Field: price
```

## Log Files

Log files are automatically written to `logs/trading_bot.log` with:
- **DEBUG level**: Full API request parameters, raw response bodies, timing
- **Rotating**: 5 MB max file size, 3 backup files

Sample log entries from successful orders are included in the `logs/` directory.

## Assumptions

- All trading targets **USDT-M Futures** (not Coin-M)
- The base URL is hardcoded to `https://testnet.binancefuture.com` (testnet only)
- Symbol validation is format-based (alphanumeric check, not verified against exchange info)
- Quantity and price precision are the user's responsibility (testnet is lenient)
- `timeInForce` for LIMIT orders defaults to `GTC` (Good Till Cancelled)
- The `recvWindow` is set to 5000ms to handle reasonable clock skew

## Project Structure

```
PrimtTradeAi/
├── bot/
│   ├── __init__.py          # Package exports
│   ├── client.py            # Binance REST client with HMAC-SHA256 signing
│   ├── orders.py            # Order placement orchestration
│   ├── validators.py        # Input validation and normalization
│   ├── logging_config.py    # Logging configuration
│   └── exceptions.py        # Custom exception hierarchy
├── logs/
│   └── trading_bot.log      # Auto-generated log file
├── cli.py                   # CLI entry point
├── .env.example             # API credentials template
├── .gitignore               # Git exclusions
├── requirements.txt         # Python dependencies
└── README.md                # This file
```
