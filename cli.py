"""
Command-Line Interface for Binance Futures Trading Bot.
Provides interactive menu and command-line arguments for trading operations.
"""

import argparse
import sys
from typing import Optional

from basic_bot import BasicBot
from config import SUPPORTED_SYMBOLS, SIDE_BUY, SIDE_SELL
from logger import setup_logger


logger = setup_logger("CLI")


def print_banner():
    """Print welcome banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║       🚀 BINANCE FUTURES TESTNET TRADING BOT 🚀              ║
║                                                              ║
║  Supports: Market | Limit | Stop-Limit | OCO Orders         ║
║  Network:  TESTNET (Paper Trading)                           ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_menu():
    """Print interactive menu options."""
    menu = """
┌─────────────────────────────────────┐
│           MAIN MENU                 │
├─────────────────────────────────────┤
│  1. Check Account Balance           │
│  2. Get Current Price               │
│  3. Place Market Order              │
│  4. Place Limit Order               │
│  5. Place Stop-Limit Order          │
│  6. Place OCO Order                 │
│  7. View Open Orders                │
│  8. Check Order Status              │
│  9. Cancel Order                    │
│ 10. View Positions                  │
│  0. Exit                            │
└─────────────────────────────────────┘
"""
    print(menu)


def validate_symbol(symbol: str) -> str:
    """Validate and return uppercase symbol."""
    symbol = symbol.upper().strip()
    if symbol not in SUPPORTED_SYMBOLS:
        print(f"⚠️  Warning: {symbol} not in common pairs, but proceeding...")
    return symbol


def validate_side(side: str) -> str:
    """Validate order side."""
    side = side.upper().strip()
    if side not in [SIDE_BUY, SIDE_SELL]:
        raise ValueError(f"Invalid side: {side}. Must be BUY or SELL")
    return side


def validate_quantity(qty: str) -> float:
    """Validate quantity input."""
    try:
        quantity = float(qty)
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        return quantity
    except ValueError as e:
        raise ValueError(f"Invalid quantity: {qty}")


def validate_price(price: str) -> float:
    """Validate price input."""
    try:
        p = float(price)
        if p <= 0:
            raise ValueError("Price must be positive")
        return p
    except ValueError:
        raise ValueError(f"Invalid price: {price}")


def get_input(prompt: str, validator=None, default=None) -> str:
    """Get validated user input."""
    while True:
        try:
            value = input(prompt).strip()
            if not value and default is not None:
                return default
            if validator:
                return validator(value)
            return value
        except ValueError as e:
            print(f"❌ Error: {e}")
        except KeyboardInterrupt:
            print("\n")
            return None


def format_order_output(order: dict):
    """Format order for display."""
    print("\n" + "=" * 50)
    print("📋 ORDER DETAILS")
    print("=" * 50)
    print(f"  Order ID:    {order.get('order_id')}")
    print(f"  Symbol:      {order.get('symbol')}")
    print(f"  Side:        {order.get('side')}")
    print(f"  Type:        {order.get('type')}")
    print(f"  Quantity:    {order.get('quantity')}")
    if order.get('price'):
        print(f"  Price:       {order.get('price')}")
    if order.get('stop_price'):
        print(f"  Stop Price:  {order.get('stop_price')}")
    print(f"  Status:      {order.get('status')}")
    if order.get('executed_qty'):
        print(f"  Executed:    {order.get('executed_qty')}")
    if order.get('avg_price'):
        print(f"  Avg Price:   {order.get('avg_price')}")
    print("=" * 50)


def interactive_mode(bot: BasicBot):
    """Run interactive CLI mode."""
    print_banner()
    
    while True:
        try:
            print_menu()
            choice = input("Enter choice (0-10): ").strip()
            
            if choice == "0":
                print("\n👋 Goodbye! Happy Trading!")
                break
            
            elif choice == "1":  # Check Balance
                asset = get_input("Enter asset (default: USDT): ", default="USDT")
                balance = bot.get_account_balance(asset.upper())
                print(f"\n💰 {balance['asset']} Balance: {balance['available']:.4f} available")
            
            elif choice == "2":  # Get Price
                symbol = get_input("Enter symbol (e.g., BTCUSDT): ", validate_symbol)
                if symbol:
                    price = bot.get_current_price(symbol)
                    print(f"\n📈 {symbol} Price: ${price:,.2f}")
            
            elif choice == "3":  # Market Order
                print("\n--- MARKET ORDER ---")
                symbol = get_input("Symbol (e.g., BTCUSDT): ", validate_symbol)
                if not symbol:
                    continue
                side = get_input("Side (BUY/SELL): ", validate_side)
                if not side:
                    continue
                quantity = get_input("Quantity: ", validate_quantity)
                if not quantity:
                    continue
                
                confirm = input(f"\n⚠️  Confirm MARKET {side} {quantity} {symbol}? (y/n): ")
                if confirm.lower() == 'y':
                    order = bot.place_market_order(symbol, side, quantity)
                    format_order_output(order)
            
            elif choice == "4":  # Limit Order
                print("\n--- LIMIT ORDER ---")
                symbol = get_input("Symbol (e.g., BTCUSDT): ", validate_symbol)
                if not symbol:
                    continue
                side = get_input("Side (BUY/SELL): ", validate_side)
                if not side:
                    continue
                quantity = get_input("Quantity: ", validate_quantity)
                if not quantity:
                    continue
                price = get_input("Price: ", validate_price)
                if not price:
                    continue
                
                confirm = input(f"\n⚠️  Confirm LIMIT {side} {quantity} {symbol} @ {price}? (y/n): ")
                if confirm.lower() == 'y':
                    order = bot.place_limit_order(symbol, side, quantity, price)
                    format_order_output(order)
            
            elif choice == "5":  # Stop-Limit Order
                print("\n--- STOP-LIMIT ORDER ---")
                symbol = get_input("Symbol (e.g., BTCUSDT): ", validate_symbol)
                if not symbol:
                    continue
                side = get_input("Side (BUY/SELL): ", validate_side)
                if not side:
                    continue
                quantity = get_input("Quantity: ", validate_quantity)
                if not quantity:
                    continue
                stop_price = get_input("Stop/Trigger Price: ", validate_price)
                if not stop_price:
                    continue
                price = get_input("Limit Price: ", validate_price)
                if not price:
                    continue
                
                confirm = input(f"\n⚠️  Confirm STOP-LIMIT {side} {quantity} {symbol} @ {price} (stop: {stop_price})? (y/n): ")
                if confirm.lower() == 'y':
                    order = bot.place_stop_limit_order(symbol, side, quantity, price, stop_price)
                    format_order_output(order)
            
            elif choice == "6":  # OCO Order
                print("\n--- OCO ORDER (Take Profit + Stop Loss) ---")
                symbol = get_input("Symbol (e.g., BTCUSDT): ", validate_symbol)
                if not symbol:
                    continue
                side = get_input("Side (BUY/SELL): ", validate_side)
                if not side:
                    continue
                quantity = get_input("Quantity: ", validate_quantity)
                if not quantity:
                    continue
                tp_price = get_input("Take Profit Price: ", validate_price)
                if not tp_price:
                    continue
                stop_price = get_input("Stop Loss Trigger Price: ", validate_price)
                if not stop_price:
                    continue
                sl_price = get_input("Stop Loss Limit Price: ", validate_price)
                if not sl_price:
                    continue
                
                confirm = input(f"\n⚠️  Confirm OCO {side} {quantity} {symbol} (TP: {tp_price}, SL: {stop_price}/{sl_price})? (y/n): ")
                if confirm.lower() == 'y':
                    orders = bot.place_oco_order(symbol, side, quantity, tp_price, stop_price, sl_price)
                    print("\n📋 TAKE PROFIT ORDER:")
                    format_order_output(orders['take_profit'])
                    print("\n📋 STOP LOSS ORDER:")
                    format_order_output(orders['stop_loss'])
            
            elif choice == "7":  # View Open Orders
                symbol = get_input("Symbol (leave empty for all): ", default="")
                orders = bot.get_open_orders(symbol if symbol else None)
                if not orders:
                    print("\n📭 No open orders")
                else:
                    print(f"\n📋 Open Orders ({len(orders)}):")
                    for o in orders:
                        print(f"  • {o['order_id']}: {o['type']} {o['side']} {o['quantity']} {o['symbol']} @ {o['price']} [{o['status']}]")
            
            elif choice == "8":  # Check Order Status
                symbol = get_input("Symbol: ", validate_symbol)
                if not symbol:
                    continue
                order_id = get_input("Order ID: ")
                if order_id:
                    order = bot.get_order_status(symbol, int(order_id))
                    format_order_output(order)
            
            elif choice == "9":  # Cancel Order
                symbol = get_input("Symbol: ", validate_symbol)
                if not symbol:
                    continue
                order_id = get_input("Order ID to cancel: ")
                if order_id:
                    confirm = input(f"⚠️  Cancel order {order_id}? (y/n): ")
                    if confirm.lower() == 'y':
                        result = bot.cancel_order(symbol, int(order_id))
                        print(f"✅ Order {order_id} cancelled")
            
            elif choice == "10":  # View Positions
                positions = bot.get_positions()
                if not positions:
                    print("\n📭 No active positions")
                else:
                    print(f"\n📊 Active Positions ({len(positions)}):")
                    for p in positions:
                        side = "LONG" if float(p['positionAmt']) > 0 else "SHORT"
                        print(f"  • {p['symbol']}: {side} {abs(float(p['positionAmt']))} @ {p['entryPrice']} (PnL: {p['unRealizedProfit']})")
            
            else:
                print("❌ Invalid choice. Please enter 0-10.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            logger.error(f"CLI Error: {e}")


def command_line_mode(args):
    """Execute single command from command line arguments."""
    try:
        bot = BasicBot()
        
        if args.action == "balance":
            balance = bot.get_account_balance(args.asset or "USDT")
            print(f"{balance['asset']}: {balance['available']:.4f}")
        
        elif args.action == "price":
            price = bot.get_current_price(args.symbol)
            print(f"{args.symbol}: ${price:,.2f}")
        
        elif args.action == "market":
            order = bot.place_market_order(args.symbol, args.side, args.quantity)
            format_order_output(order)
        
        elif args.action == "limit":
            order = bot.place_limit_order(args.symbol, args.side, args.quantity, args.price)
            format_order_output(order)
        
        elif args.action == "stop-limit":
            order = bot.place_stop_limit_order(
                args.symbol, args.side, args.quantity, 
                args.price, args.stop_price
            )
            format_order_output(order)
        
        elif args.action == "status":
            order = bot.get_order_status(args.symbol, args.order_id)
            format_order_output(order)
        
        elif args.action == "cancel":
            bot.cancel_order(args.symbol, args.order_id)
            print(f"Order {args.order_id} cancelled")
        
        elif args.action == "orders":
            orders = bot.get_open_orders(args.symbol)
            for o in orders:
                print(f"{o['order_id']}: {o['type']} {o['side']} {o['quantity']} {o['symbol']} @ {o['price']}")
        
        elif args.action == "positions":
            positions = bot.get_positions()
            for p in positions:
                print(f"{p['symbol']}: {p['positionAmt']} @ {p['entryPrice']}")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py                                    # Interactive mode
  python cli.py --action balance                   # Check USDT balance
  python cli.py --action price --symbol BTCUSDT    # Get BTC price
  python cli.py --action market --symbol BTCUSDT --side BUY --quantity 0.001
  python cli.py --action limit --symbol BTCUSDT --side BUY --quantity 0.001 --price 50000
        """
    )
    
    parser.add_argument("--action", choices=[
        "balance", "price", "market", "limit", "stop-limit",
        "status", "cancel", "orders", "positions"
    ], help="Action to perform")
    
    parser.add_argument("--symbol", type=str, help="Trading symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument("--quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Limit price")
    parser.add_argument("--stop-price", type=float, dest="stop_price", help="Stop trigger price")
    parser.add_argument("--order-id", type=int, dest="order_id", help="Order ID for status/cancel")
    parser.add_argument("--asset", type=str, default="USDT", help="Asset for balance check")
    
    args = parser.parse_args()
    
    if args.action:
        command_line_mode(args)
    else:
        # Interactive mode
        try:
            bot = BasicBot()
            interactive_mode(bot)
        except ValueError as e:
            print(f"❌ Configuration Error: {e}")
            print("\n💡 Please create a .env file with your API credentials:")
            print("   BINANCE_API_KEY=your_api_key")
            print("   BINANCE_API_SECRET=your_api_secret")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
