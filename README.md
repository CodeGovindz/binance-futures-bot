# Binance Futures Testnet Trading Bot

A Python trading bot for placing market, limit, stop-limit, and OCO orders on Binance Futures Testnet (USDT-M).

## Features

- ✅ Market Orders (instant execution)
- ✅ Limit Orders (specific price)
- ✅ Stop-Limit Orders (conditional)
- ✅ OCO Orders (take-profit + stop-loss)
- ✅ Interactive CLI with menu
- ✅ Command-line arguments
- ✅ Comprehensive logging

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Credentials

Create a `.env` file in the project root:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

> **Note**: Get your testnet API keys from https://testnet.binancefuture.com

## Usage

### Interactive Mode

```bash
python cli.py
```

This opens an interactive menu where you can:
- Check account balance
- Get current prices
- Place different order types
- View and manage orders

### Command-Line Mode

```bash
# Check balance
python cli.py --action balance

# Get price
python cli.py --action price --symbol BTCUSDT

# Place market order
python cli.py --action market --symbol BTCUSDT --side BUY --quantity 0.001

# Place limit order
python cli.py --action limit --symbol BTCUSDT --side BUY --quantity 0.001 --price 50000

# Place stop-limit order
python cli.py --action stop-limit --symbol BTCUSDT --side SELL --quantity 0.001 --price 45000 --stop-price 46000

# Check order status
python cli.py --action status --symbol BTCUSDT --order-id 12345

# Cancel order
python cli.py --action cancel --symbol BTCUSDT --order-id 12345

# View open orders
python cli.py --action orders --symbol BTCUSDT

# View positions
python cli.py --action positions
```

### Using BasicBot Directly

```python
from basic_bot import BasicBot

# Initialize bot
bot = BasicBot()

# Check balance
balance = bot.get_account_balance("USDT")
print(f"Balance: {balance['available']}")

# Get price
price = bot.get_current_price("BTCUSDT")

# Place market order
order = bot.place_market_order("BTCUSDT", "BUY", 0.001)

# Place limit order
order = bot.place_limit_order("BTCUSDT", "BUY", 0.001, 50000)

# Place stop-limit order
order = bot.place_stop_limit_order("BTCUSDT", "SELL", 0.001, 45000, 46000)

# Place OCO order (take-profit + stop-loss)
orders = bot.place_oco_order("BTCUSDT", "SELL", 0.001, 55000, 45000, 44500)
```

## Project Structure

```
├── basic_bot.py      # Main trading bot class
├── config.py         # Configuration and API settings
├── cli.py            # Command-line interface
├── logger.py         # Logging utilities
├── requirements.txt  # Python dependencies
├── .env              # API credentials (not in git)
└── README.md         # This file
```

## Logging

All API requests and responses are logged to:
- **Console**: INFO level and above
- **File**: `trading_bot.log` (DEBUG level)

## Supported Symbols

BTCUSDT, ETHUSDT, BNBUSDT, XRPUSDT, ADAUSDT, DOGEUSDT, SOLUSDT, DOTUSDT, MATICUSDT, LTCUSDT

## ⚠️ Disclaimer

This bot is designed for **TESTNET use only**. Always test thoroughly before using with real funds. Trading involves risk.
