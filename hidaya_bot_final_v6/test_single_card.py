#!/usr/bin/env python3
"""
Single Card Test Script
Tests a single card through the API
"""

import requests
import json
import time
from datetime import datetime

API_URL = "http://localhost:8000"

# Test card
TEST_CARD = "4532123456789012|12|25|123"
USER_ID = 987654321

print("="*70)
print("  INFERNO BOT - SINGLE CARD TEST")
print("="*70)
print(f"\n⏱️  Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"🎯 Test Card: {TEST_CARD[:4]}...{TEST_CARD[-4:]}")
print(f"👤 User ID: {USER_ID}")
print("\n⏳ Processing card through gateway (this may take 30-60 seconds)...\n")

try:
    start_time = time.time()
    
    # Make the API request
    response = requests.post(
        f"{API_URL}/api/check",
        json={
            "card_data": TEST_CARD,
            "user_id": USER_ID,
            "username": "test_user"
        },
        timeout=120
    )
    
    elapsed_time = time.time() - start_time
    
    print(f"✅ Response received in {elapsed_time:.1f} seconds\n")
    
    if response.status_code == 200:
        data = response.json()
        
        if data.get("success"):
            print("="*70)
            print("  CARD CHECK RESULT")
            print("="*70)
            
            print(f"\n✅ Status: {data.get('status', 'Unknown')}")
            print(f"📝 Response: {data.get('response', 'N/A')}")
            
            bin_data = data.get('bin', {})
            if bin_data:
                print(f"\n📊 BIN Information:")
                print(f"   • BIN: {data.get('cc', 'N/A')[:6]}")
                print(f"   • Scheme: {bin_data.get('scheme', 'N/A')}")
                print(f"   • Brand: {bin_data.get('brand', 'N/A')}")
                print(f"   • Type: {bin_data.get('type', 'N/A')}")
                print(f"   • Bank: {bin_data.get('bank', 'N/A')}")
                print(f"   • Country: {bin_data.get('country', 'N/A')} {bin_data.get('emoji', '')}")
            
            print(f"\n⏰ Timestamp: {data.get('timestamp', 'N/A')}")
            
            print("\n" + "="*70)
            print("  FULL RESPONSE (JSON)")
            print("="*70)
            print(json.dumps(data, indent=2))
            
        else:
            print(f"❌ Error: {data.get('message', 'Unknown error')}")
    else:
        print(f"❌ HTTP Error {response.status_code}")
        print(f"Response: {response.text}")

except requests.exceptions.Timeout:
    print("❌ Request timeout - Gateway processing took too long")
except requests.exceptions.ConnectionError:
    print("❌ Connection error - API server may not be running")
    print(f"   Make sure to run: python server.py")
except Exception as e:
    print(f"❌ Error: {str(e)}")

print(f"\n⏱️  Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*70)
