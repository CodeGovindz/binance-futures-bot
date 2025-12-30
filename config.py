"""
Configuration module for Binance Futures Testnet Trading Bot.
Handles API credentials and trading parameters.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Credentials (loaded from environment variables for security)
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")

# Testnet Configuration
TESTNET_ENABLED = True
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"
FUTURES_TESTNET_API_URL = "https://testnet.binancefuture.com/fapi"

# Default Trading Parameters
DEFAULT_SYMBOL = "BTCUSDT"
DEFAULT_LEVERAGE = 1

# Supported symbols (common USDT-M futures pairs)
SUPPORTED_SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT",
    "DOGEUSDT", "SOLUSDT", "DOTUSDT", "MATICUSDT", "LTCUSDT"
]

# Order sides
SIDE_BUY = "BUY"
SIDE_SELL = "SELL"

# Order types
ORDER_TYPE_MARKET = "MARKET"
ORDER_TYPE_LIMIT = "LIMIT"
ORDER_TYPE_STOP = "STOP"
ORDER_TYPE_STOP_MARKET = "STOP_MARKET"
ORDER_TYPE_TAKE_PROFIT = "TAKE_PROFIT"
ORDER_TYPE_TAKE_PROFIT_MARKET = "TAKE_PROFIT_MARKET"

# Time in force options
TIME_IN_FORCE_GTC = "GTC"  # Good Till Cancel
TIME_IN_FORCE_IOC = "IOC"  # Immediate or Cancel
TIME_IN_FORCE_FOK = "FOK"  # Fill or Kill

# Logging configuration
LOG_FILE = "trading_bot.log"
LOG_LEVEL = "INFO"
