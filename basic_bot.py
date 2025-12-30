"""
BasicBot - Binance Futures Testnet Trading Bot
Supports market, limit, stop-limit, and OCO orders on USDT-M Futures.

Uses direct REST API calls to the Binance Futures Testnet.
"""

import hmac
import hashlib
import time
import requests
from urllib.parse import urlencode
from typing import Optional, Dict, Any, List

from config import (
    API_KEY, API_SECRET, TESTNET_ENABLED,
    FUTURES_TESTNET_URL, DEFAULT_SYMBOL,
    SIDE_BUY, SIDE_SELL,
    ORDER_TYPE_MARKET, ORDER_TYPE_LIMIT, ORDER_TYPE_STOP,
    TIME_IN_FORCE_GTC, SUPPORTED_SYMBOLS
)
from logger import (
    setup_logger, log_api_request, log_api_response,
    log_order, log_error
)


class BasicBot:
    """
    A trading bot for Binance Futures Testnet.
    Supports market, limit, stop-limit, and OCO orders.
    Uses direct REST API calls for proper testnet support.
    """
    
    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True):
        """
        Initialize the trading bot with API credentials.
        
        Args:
            api_key: Binance API key (uses config if not provided)
            api_secret: Binance API secret (uses config if not provided)
            testnet: Whether to use testnet (default: True)
        """
        self.logger = setup_logger("BasicBot")
        self.api_key = api_key or API_KEY
        self.api_secret = api_secret or API_SECRET
        self.testnet = testnet
        
        if not self.api_key or not self.api_secret:
            self.logger.error("API credentials not provided. Please set BINANCE_API_KEY and BINANCE_API_SECRET in .env file")
            raise ValueError("API credentials are required")
        
        # Set base URL based on environment
        if testnet:
            self.base_url = "https://testnet.binancefuture.com"
            self.logger.info(f"Using Binance Futures Testnet: {self.base_url}")
        else:
            self.base_url = "https://fapi.binance.com"
            self.logger.info("Using Binance Futures (LIVE) - BE CAREFUL!")
        
        # Create session for connection reuse
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        
        # Test connection
        self._test_connection()
    
    def _generate_signature(self, params: dict) -> str:
        """Generate HMAC SHA256 signature for request."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        return int(time.time() * 1000)
    
    def _make_request(self, method: str, endpoint: str, params: dict = None, signed: bool = False) -> dict:
        """
        Make a request to the Binance API.
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint path
            params: Request parameters
            signed: Whether request needs signature
            
        Returns:
            API response as dictionary
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}
        
        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._generate_signature(params)
        
        log_api_request(self.logger, method, endpoint, params)
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                response = self.session.post(url, data=params)
            elif method == "DELETE":
                response = self.session.delete(url, params=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            data = response.json()
            
            if response.status_code != 200:
                log_api_response(self.logger, data, success=False)
                error_msg = data.get("msg", "Unknown error")
                error_code = data.get("code", -1)
                raise Exception(f"API Error (code={error_code}): {error_msg}")
            
            log_api_response(self.logger, data)
            return data
            
        except requests.RequestException as e:
            log_error(self.logger, e, f"Request to {endpoint}")
            raise
    
    def _test_connection(self) -> bool:
        """Test API connection by fetching server time."""
        try:
            result = self._make_request("GET", "/fapi/v1/time")
            server_time = result.get("serverTime")
            self.logger.info(f"API connection successful. Server time: {server_time}")
            return True
        except Exception as e:
            log_error(self.logger, e, "Connection test")
            raise
    
    def get_account_balance(self, asset: str = "USDT") -> Dict[str, Any]:
        """
        Get account balance for a specific asset.
        
        Args:
            asset: Asset symbol (default: USDT)
            
        Returns:
            Balance information dictionary
        """
        try:
            balances = self._make_request("GET", "/fapi/v2/balance", signed=True)
            
            for balance in balances:
                if balance["asset"] == asset:
                    # Handle different response formats (testnet vs live may differ)
                    available = float(balance.get("availableBalance", 
                                     balance.get("withdrawAvailable", 
                                     balance.get("balance", 0))))
                    result = {
                        "asset": asset,
                        "balance": float(balance["balance"]),
                        "available": available,
                        "cross_wallet": float(balance.get("crossWalletBalance", 0))
                    }
                    self.logger.info(f"Balance: {result['available']:.4f} {asset} available")
                    return result
            
            self.logger.warning(f"Asset {asset} not found in account")
            return {"asset": asset, "balance": 0, "available": 0}
            
        except Exception as e:
            log_error(self.logger, e, "get_account_balance")
            raise
    
    def get_current_price(self, symbol: str = DEFAULT_SYMBOL) -> float:
        """
        Get current market price for a symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            
        Returns:
            Current price as float
        """
        try:
            ticker = self._make_request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})
            price = float(ticker["price"])
            self.logger.info(f"Current {symbol} price: {price:.2f}")
            return price
            
        except Exception as e:
            log_error(self.logger, e, "get_current_price")
            raise
    
    def get_symbol_info(self, symbol: str = DEFAULT_SYMBOL) -> Dict[str, Any]:
        """Get trading rules for a symbol (min qty, tick size, etc.)."""
        try:
            exchange_info = self._make_request("GET", "/fapi/v1/exchangeInfo")
            for s in exchange_info["symbols"]:
                if s["symbol"] == symbol:
                    return s
            return {}
        except Exception as e:
            log_error(self.logger, e, "get_symbol_info")
            raise
    
    def _validate_order_params(self, symbol: str, side: str, quantity: float, price: float = None) -> bool:
        """Validate order parameters before placing."""
        if symbol not in SUPPORTED_SYMBOLS:
            self.logger.warning(f"Symbol {symbol} not in supported list, proceeding anyway")
        
        if side not in [SIDE_BUY, SIDE_SELL]:
            raise ValueError(f"Invalid side: {side}. Must be BUY or SELL")
        
        if quantity <= 0:
            raise ValueError(f"Quantity must be positive: {quantity}")
        
        if price is not None and price <= 0:
            raise ValueError(f"Price must be positive: {price}")
        
        return True
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """
        Place a market order.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            quantity: Order quantity
            
        Returns:
            Order response dictionary
        """
        self._validate_order_params(symbol, side, quantity)
        
        try:
            self.logger.info(f"Placing MARKET {side} order: {quantity} {symbol}")
            
            params = {
                "symbol": symbol,
                "side": side,
                "type": ORDER_TYPE_MARKET,
                "quantity": quantity
            }
            
            order = self._make_request("POST", "/fapi/v1/order", params, signed=True)
            
            log_order(self.logger, "MARKET", symbol, side, quantity, status="EXECUTED")
            self.logger.info(f"Order ID: {order['orderId']} | Status: {order['status']}")
            
            return self._format_order_response(order)
            
        except Exception as e:
            log_error(self.logger, e, "place_market_order")
            raise
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, 
                          price: float, time_in_force: str = TIME_IN_FORCE_GTC) -> Dict[str, Any]:
        """
        Place a limit order.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            quantity: Order quantity
            price: Limit price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response dictionary
        """
        self._validate_order_params(symbol, side, quantity, price)
        
        try:
            self.logger.info(f"Placing LIMIT {side} order: {quantity} {symbol} @ {price}")
            
            params = {
                "symbol": symbol,
                "side": side,
                "type": ORDER_TYPE_LIMIT,
                "quantity": quantity,
                "price": price,
                "timeInForce": time_in_force
            }
            
            order = self._make_request("POST", "/fapi/v1/order", params, signed=True)
            
            log_order(self.logger, "LIMIT", symbol, side, quantity, price, status="PLACED")
            self.logger.info(f"Order ID: {order['orderId']} | Status: {order['status']}")
            
            return self._format_order_response(order)
            
        except Exception as e:
            log_error(self.logger, e, "place_limit_order")
            raise
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float,
                               price: float, stop_price: float,
                               time_in_force: str = TIME_IN_FORCE_GTC) -> Dict[str, Any]:
        """
        Place a stop-limit order.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            quantity: Order quantity
            price: Limit price (execution price)
            stop_price: Stop trigger price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response dictionary
        """
        self._validate_order_params(symbol, side, quantity, price)
        
        if stop_price <= 0:
            raise ValueError(f"Stop price must be positive: {stop_price}")
        
        try:
            self.logger.info(f"Placing STOP-LIMIT {side} order: {quantity} {symbol} @ {price}, stop @ {stop_price}")
            
            params = {
                "symbol": symbol,
                "side": side,
                "type": ORDER_TYPE_STOP,
                "quantity": quantity,
                "price": price,
                "stopPrice": stop_price,
                "timeInForce": time_in_force
            }
            
            order = self._make_request("POST", "/fapi/v1/order", params, signed=True)
            
            log_order(self.logger, "STOP-LIMIT", symbol, side, quantity, price, status="PLACED")
            self.logger.info(f"Order ID: {order['orderId']} | Status: {order['status']} | Stop: {stop_price}")
            
            return self._format_order_response(order)
            
        except Exception as e:
            log_error(self.logger, e, "place_stop_limit_order")
            raise
    
    def place_oco_order(self, symbol: str, side: str, quantity: float,
                        price: float, stop_price: float, 
                        stop_limit_price: float) -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-Other) order.
        For futures, this creates two separate orders (take-profit + stop-loss).
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            quantity: Order quantity
            price: Take profit price (limit order)
            stop_price: Stop loss trigger price
            stop_limit_price: Stop loss limit price
            
        Returns:
            Combined order responses
        """
        self._validate_order_params(symbol, side, quantity, price)
        
        try:
            self.logger.info(f"Placing OCO {side} orders: {quantity} {symbol}")
            self.logger.info(f"  Take Profit: {price} | Stop Loss: {stop_price}/{stop_limit_price}")
            
            # Take Profit order
            tp_params = {
                "symbol": symbol,
                "side": side,
                "type": ORDER_TYPE_LIMIT,
                "quantity": quantity,
                "price": price,
                "timeInForce": TIME_IN_FORCE_GTC,
                "reduceOnly": "true"
            }
            tp_order = self._make_request("POST", "/fapi/v1/order", tp_params, signed=True)
            
            # Stop Loss order
            sl_params = {
                "symbol": symbol,
                "side": side,
                "type": ORDER_TYPE_STOP,
                "quantity": quantity,
                "price": stop_limit_price,
                "stopPrice": stop_price,
                "timeInForce": TIME_IN_FORCE_GTC,
                "reduceOnly": "true"
            }
            sl_order = self._make_request("POST", "/fapi/v1/order", sl_params, signed=True)
            
            result = {
                "take_profit": self._format_order_response(tp_order),
                "stop_loss": self._format_order_response(sl_order)
            }
            
            self.logger.info(f"OCO Orders placed - TP ID: {tp_order['orderId']}, SL ID: {sl_order['orderId']}")
            
            return result
            
        except Exception as e:
            log_error(self.logger, e, "place_oco_order")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get the status of an order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID to check
            
        Returns:
            Order status dictionary
        """
        try:
            params = {"symbol": symbol, "orderId": order_id}
            order = self._make_request("GET", "/fapi/v1/order", params, signed=True)
            
            self.logger.info(f"Order {order_id} status: {order['status']}")
            return self._format_order_response(order)
            
        except Exception as e:
            log_error(self.logger, e, "get_order_status")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an open order.
        
        Args:
            symbol: Trading pair
            order_id: Order ID to cancel
            
        Returns:
            Cancellation response
        """
        try:
            self.logger.info(f"Cancelling order {order_id} for {symbol}")
            
            params = {"symbol": symbol, "orderId": order_id}
            result = self._make_request("DELETE", "/fapi/v1/order", params, signed=True)
            
            self.logger.info(f"Order {order_id} cancelled successfully")
            return self._format_order_response(result)
            
        except Exception as e:
            log_error(self.logger, e, "cancel_order")
            raise
    
    def get_open_orders(self, symbol: str = None) -> List[Dict[str, Any]]:
        """
        Get all open orders.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of open orders
        """
        try:
            params = {}
            if symbol:
                params["symbol"] = symbol
                
            orders = self._make_request("GET", "/fapi/v1/openOrders", params, signed=True)
            
            self.logger.info(f"Found {len(orders)} open orders")
            return [self._format_order_response(o) for o in orders]
            
        except Exception as e:
            log_error(self.logger, e, "get_open_orders")
            raise
    
    def get_positions(self, symbol: str = None) -> List[Dict[str, Any]]:
        """Get current positions."""
        try:
            params = {}
            if symbol:
                params["symbol"] = symbol
                
            positions = self._make_request("GET", "/fapi/v2/positionRisk", params, signed=True)
            
            # Filter for non-zero positions
            active = [p for p in positions if float(p.get("positionAmt", 0)) != 0]
            
            self.logger.info(f"Found {len(active)} active positions")
            return active
            
        except Exception as e:
            log_error(self.logger, e, "get_positions")
            raise
    
    def _format_order_response(self, order: Dict) -> Dict[str, Any]:
        """Format order response for consistent output."""
        return {
            "order_id": order.get("orderId"),
            "symbol": order.get("symbol"),
            "side": order.get("side"),
            "type": order.get("type"),
            "quantity": float(order.get("origQty", 0)),
            "price": float(order.get("price", 0)),
            "stop_price": float(order.get("stopPrice", 0)) if order.get("stopPrice") else None,
            "status": order.get("status"),
            "executed_qty": float(order.get("executedQty", 0)),
            "avg_price": float(order.get("avgPrice", 0)) if order.get("avgPrice") else None,
            "time": order.get("updateTime"),
            "time_in_force": order.get("timeInForce")
        }


# Quick test if run directly
if __name__ == "__main__":
    try:
        bot = BasicBot()
        print("\n=== Binance Futures Testnet Bot ===")
        print(f"Connection: OK")
        
        # Get balance
        balance = bot.get_account_balance()
        print(f"USDT Balance: {balance['available']:.4f}")
        
        # Get BTC price
        price = bot.get_current_price("BTCUSDT")
        print(f"BTCUSDT Price: ${price:,.2f}")
        
    except Exception as e:
        print(f"Error: {e}")
