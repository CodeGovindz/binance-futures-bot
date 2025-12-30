"""
Logging utility module for the Trading Bot.
Handles file and console logging with timestamps.
"""

import logging
import sys
from datetime import datetime
from config import LOG_FILE, LOG_LEVEL


def setup_logger(name: str = "TradingBot") -> logging.Logger:
    """
    Set up and configure the logger for the trading bot.
    
    Args:
        name: Logger name identifier
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    
    # Avoid adding duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler with color formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_format)
    
    # File handler for detailed logs
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_format)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def log_api_request(logger: logging.Logger, method: str, endpoint: str, params: dict = None):
    """Log API request details."""
    logger.debug(f"API Request: {method} {endpoint}")
    if params:
        # Mask sensitive data
        safe_params = {k: ("***" if k in ["signature", "apiKey"] else v) for k, v in params.items()}
        logger.debug(f"Parameters: {safe_params}")


def log_api_response(logger: logging.Logger, response: dict, success: bool = True):
    """Log API response details."""
    if success:
        logger.debug(f"API Response: {response}")
    else:
        logger.error(f"API Error Response: {response}")


def log_order(logger: logging.Logger, order_type: str, symbol: str, side: str, 
              quantity: float, price: float = None, status: str = "PLACED"):
    """Log order details in a structured format."""
    price_str = f"@ {price}" if price else "@ MARKET"
    logger.info(f"ORDER {status}: {order_type} {side} {quantity} {symbol} {price_str}")


def log_error(logger: logging.Logger, error: Exception, context: str = ""):
    """Log error with context."""
    logger.error(f"Error in {context}: {type(error).__name__} - {str(error)}")
