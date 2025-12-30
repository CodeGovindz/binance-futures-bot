"""
Test script to verify API connectivity and credentials.
Run this to check if your API keys are working correctly.
"""

import hmac
import hashlib
import time
import requests
from urllib.parse import urlencode
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")
BASE_URL = "https://testnet.binancefuture.com"


def test_connection():
    """Test 1: Public endpoint - no auth required"""
    print("=" * 60)
    print("TEST 1: Public Endpoint (Server Time)")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/fapi/v1/time")
        data = response.json()
        print(f"✅ SUCCESS: Server time = {data['serverTime']}")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_price():
    """Test 2: Public endpoint - get BTC price"""
    print("\n" + "=" * 60)
    print("TEST 2: Public Endpoint (BTCUSDT Price)")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/fapi/v1/ticker/price", params={"symbol": "BTCUSDT"})
        data = response.json()
        print(f"✅ SUCCESS: BTCUSDT price = ${float(data['price']):,.2f}")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_signed_endpoint():
    """Test 3: Signed endpoint - requires valid API keys"""
    print("\n" + "=" * 60)
    print("TEST 3: Signed Endpoint (Account Balance)")
    print("=" * 60)
    
    if not API_KEY or not API_SECRET:
        print("❌ FAILED: API keys not found in .env file")
        print("   Please create a .env file with:")
        print("   BINANCE_API_KEY=your_key")
        print("   BINANCE_API_SECRET=your_secret")
        return False
    
    print(f"   API Key (first 10 chars): {API_KEY[:10]}...")
    
    # Create signature
    timestamp = int(time.time() * 1000)
    params = {"timestamp": timestamp}
    query_string = urlencode(params)
    signature = hmac.new(
        API_SECRET.encode('utf-8'),
        query_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    params["signature"] = signature
    
    headers = {"X-MBX-APIKEY": API_KEY}
    
    try:
        response = requests.get(
            f"{BASE_URL}/fapi/v2/balance",
            params=params,
            headers=headers
        )
        data = response.json()
        
        if response.status_code == 200:
            # Find USDT balance
            usdt = next((b for b in data if b["asset"] == "USDT"), None)
            if usdt:
                print(f"✅ SUCCESS: USDT Balance = {float(usdt['balance']):.4f}")
            else:
                print(f"✅ SUCCESS: Got {len(data)} assets")
            return True
        else:
            error_code = data.get("code", "unknown")
            error_msg = data.get("msg", "unknown error")
            print(f"❌ FAILED: Error {error_code} - {error_msg}")
            
            if error_code == -2015:
                print("\n💡 SOLUTION:")
                print("   This error means your API key is invalid or not for Futures Testnet.")
                print("   Please follow these steps:")
                print("   1. Go to https://testnet.binancefuture.com")
                print("   2. Log in with your Binance account (or GitHub)")
                print("   3. Click on your profile → API Management")
                print("   4. Generate NEW API keys specifically for Futures Testnet")
                print("   5. Update your .env file with the new keys")
                print("   6. Run this test again")
            return False
            
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def main():
    print("\n" + "🔬 BINANCE FUTURES TESTNET - CONNECTION TEST 🔬".center(60))
    print("=" * 60)
    
    test1 = test_connection()
    test2 = test_price()
    test3 = test_signed_endpoint()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Public endpoints:  {'✅ PASS' if test1 and test2 else '❌ FAIL'}")
    print(f"Signed endpoints:  {'✅ PASS' if test3 else '❌ FAIL'}")
    
    if not test3:
        print("\n⚠️  Your trading bot will NOT work until signed endpoints pass!")
    else:
        print("\n🎉 All tests passed! Your trading bot is ready to use.")


if __name__ == "__main__":
    main()
