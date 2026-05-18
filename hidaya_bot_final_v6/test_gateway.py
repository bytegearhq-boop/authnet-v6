"""
Test Script for Inferno Bot - Hidaya Gateway
Tests the gateway logic and API endpoints
"""

import requests
import json
import time
from typing import Dict, List
from utils import CardValidator

# Configuration
API_URL = "http://localhost:8000"
TEST_USER_ID = 123456789
TEST_USERNAME = "test_user"

# Test card data (format: cc|mm|yy|cvv)
TEST_CARDS = [
    "4532123456789012|12|25|123",  # Valid format
    "5425233010103442|06|25|222",  # Valid format
    "378282246310005|08|25|1234",  # Valid format (Amex)
]

# Invalid test cards
INVALID_CARDS = [
    "4532123456789012|13|25|123",  # Invalid month
    "453212345678901|12|25|123",   # Invalid card length
    "4532123456789012|12|2025|123", # Invalid year format
    "4532123456789012|12|25|12",    # Invalid CVV length
]


class GatewayTester:
    """Test suite for Hidaya Gateway"""
    
    def __init__(self, api_url: str = API_URL):
        self.api_url = api_url
        self.session = requests.Session()
        self.results = {
            "passed": 0,
            "failed": 0,
            "errors": []
        }
    
    def print_header(self, title: str):
        """Print test section header"""
        print("\n" + "="*60)
        print(f"  {title}")
        print("="*60)
    
    def print_test(self, test_name: str, status: str, details: str = ""):
        """Print test result"""
        status_symbol = "✅" if status == "PASS" else "❌"
        print(f"{status_symbol} {test_name}: {status}")
        if details:
            print(f"   └─ {details}")
    
    def test_health_check(self) -> bool:
        """Test health check endpoint"""
        self.print_header("Health Check Test")
        try:
            response = self.session.get(f"{self.api_url}/health")
            if response.status_code == 200:
                data = response.json()
                self.print_test("Health Check", "PASS", f"Status: {data['status']}")
                self.results["passed"] += 1
                return True
            else:
                self.print_test("Health Check", "FAIL", f"Status code: {response.status_code}")
                self.results["failed"] += 1
                return False
        except Exception as e:
            self.print_test("Health Check", "FAIL", str(e))
            self.results["failed"] += 1
            self.results["errors"].append(str(e))
            return False
    
    def test_user_registration(self) -> bool:
        """Test user registration"""
        self.print_header("User Registration Test")
        try:
            payload = {
                "user_id": TEST_USER_ID,
                "username": TEST_USERNAME,
                "plan": "premium"
            }
            response = self.session.post(f"{self.api_url}/api/users/register", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.print_test("User Registration", "PASS", f"User ID: {data['user_id']}")
                    self.results["passed"] += 1
                    return True
                else:
                    self.print_test("User Registration", "FAIL", data.get("message", "Unknown error"))
                    self.results["failed"] += 1
                    return False
            else:
                self.print_test("User Registration", "FAIL", f"Status code: {response.status_code}")
                self.results["failed"] += 1
                return False
        except Exception as e:
            self.print_test("User Registration", "FAIL", str(e))
            self.results["failed"] += 1
            self.results["errors"].append(str(e))
            return False
    
    def test_get_user(self) -> bool:
        """Test get user endpoint"""
        self.print_header("Get User Test")
        try:
            response = self.session.get(f"{self.api_url}/api/users/{TEST_USER_ID}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    user = data.get("user", {})
                    self.print_test("Get User", "PASS", f"Username: {user.get('username')}, Plan: {user.get('plan')}")
                    self.results["passed"] += 1
                    return True
                else:
                    self.print_test("Get User", "FAIL", data.get("error", "Unknown error"))
                    self.results["failed"] += 1
                    return False
            else:
                self.print_test("Get User", "FAIL", f"Status code: {response.status_code}")
                self.results["failed"] += 1
                return False
        except Exception as e:
            self.print_test("Get User", "FAIL", str(e))
            self.results["failed"] += 1
            self.results["errors"].append(str(e))
            return False
    
    def test_card_validation(self) -> bool:
        """Test card validation"""
        self.print_header("Card Validation Test")
        
        all_passed = True
        
        # Test valid cards
        print("\nTesting valid card formats:")
        for card in TEST_CARDS:
            is_valid, msg = CardValidator.validate_card_format(card)
            if is_valid:
                card_type = CardValidator.get_card_type(card.split("|")[0])
                self.print_test(f"Card {card[:4]}...", "PASS", f"Type: {card_type}")
                self.results["passed"] += 1
            else:
                self.print_test(f"Card {card[:4]}...", "FAIL", msg)
                self.results["failed"] += 1
                all_passed = False
        
        # Test invalid cards
        print("\nTesting invalid card formats:")
        for card in INVALID_CARDS:
            is_valid, msg = CardValidator.validate_card_format(card)
            if not is_valid:
                self.print_test(f"Card {card[:4]}...", "PASS", f"Correctly rejected: {msg}")
                self.results["passed"] += 1
            else:
                self.print_test(f"Card {card[:4]}...", "FAIL", "Should have been rejected")
                self.results["failed"] += 1
                all_passed = False
        
        return all_passed
    
    def test_card_check(self, card_data: str) -> bool:
        """Test card check endpoint"""
        try:
            payload = {
                "card_data": card_data,
                "user_id": TEST_USER_ID,
                "username": TEST_USERNAME
            }
            
            response = self.session.post(f"{self.api_url}/api/check", json=payload, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    return True, data
                else:
                    return False, data.get("message", "Unknown error")
            else:
                return False, f"Status code: {response.status_code}"
        except Exception as e:
            return False, str(e)
    
    def test_card_checks(self) -> bool:
        """Test card checking"""
        self.print_header("Card Check Test")
        
        print(f"\nTesting {len(TEST_CARDS)} valid cards through gateway...")
        print("Note: This may take a while as it processes through the actual gateway\n")
        
        all_passed = True
        
        for i, card in enumerate(TEST_CARDS, 1):
            card_display = f"{card[:4]}...{card[-4:]}"
            print(f"[{i}/{len(TEST_CARDS)}] Testing card: {card_display}")
            
            success, result = self.test_card_check(card)
            
            if success:
                status = result.get("status", "Unknown")
                response = result.get("response", "")
                self.print_test(f"Card {card_display}", "PASS", f"Status: {status}")
                self.results["passed"] += 1
            else:
                self.print_test(f"Card {card_display}", "FAIL", str(result))
                self.results["failed"] += 1
                all_passed = False
            
            # Add delay between requests to avoid rate limiting
            if i < len(TEST_CARDS):
                time.sleep(2)
        
        return all_passed
    
    def test_statistics(self) -> bool:
        """Test statistics endpoint"""
        self.print_header("Statistics Test")
        try:
            response = self.session.get(f"{self.api_url}/api/stats")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    stats = data.get("statistics", {})
                    self.print_test("Statistics", "PASS", 
                        f"Users: {stats.get('total_users')}, API Calls: {stats.get('total_api_calls')}")
                    self.results["passed"] += 1
                    return True
                else:
                    self.print_test("Statistics", "FAIL", data.get("error", "Unknown error"))
                    self.results["failed"] += 1
                    return False
            else:
                self.print_test("Statistics", "FAIL", f"Status code: {response.status_code}")
                self.results["failed"] += 1
                return False
        except Exception as e:
            self.print_test("Statistics", "FAIL", str(e))
            self.results["failed"] += 1
            self.results["errors"].append(str(e))
            return False
    
    def test_logs(self) -> bool:
        """Test logs endpoint"""
        self.print_header("Logs Test")
        try:
            response = self.session.get(f"{self.api_url}/api/logs?limit=10")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    logs = data.get("logs", [])
                    self.print_test("Logs", "PASS", f"Retrieved {len(logs)} log entries")
                    self.results["passed"] += 1
                    return True
                else:
                    self.print_test("Logs", "FAIL", data.get("error", "Unknown error"))
                    self.results["failed"] += 1
                    return False
            else:
                self.print_test("Logs", "FAIL", f"Status code: {response.status_code}")
                self.results["failed"] += 1
                return False
        except Exception as e:
            self.print_test("Logs", "FAIL", str(e))
            self.results["failed"] += 1
            self.results["errors"].append(str(e))
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n" + "="*60)
        print("  INFERNO BOT - HIDAYA GATEWAY TEST SUITE")
        print("="*60)
        
        # Check if API is running
        try:
            self.session.get(f"{self.api_url}/health", timeout=5)
        except:
            print("\n❌ ERROR: API server is not running!")
            print(f"   Please start the server with: python server.py")
            print(f"   API URL: {self.api_url}")
            return
        
        # Run tests
        self.test_health_check()
        self.test_user_registration()
        self.test_get_user()
        self.test_card_validation()
        # self.test_card_checks()  # Uncomment to test actual gateway
        self.test_statistics()
        self.test_logs()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        self.print_header("Test Summary")
        
        total = self.results["passed"] + self.results["failed"]
        pass_rate = (self.results["passed"] / total * 100) if total > 0 else 0
        
        print(f"\nTotal Tests: {total}")
        print(f"Passed: {self.results['passed']} ✅")
        print(f"Failed: {self.results['failed']} ❌")
        print(f"Pass Rate: {pass_rate:.1f}%")
        
        if self.results["errors"]:
            print(f"\nErrors ({len(self.results['errors'])}):")
            for error in self.results["errors"]:
                print(f"  • {error}")
        
        print("\n" + "="*60)


def main():
    """Main test function"""
    tester = GatewayTester()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
