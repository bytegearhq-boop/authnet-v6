"""
Utility functions for Inferno Bot - Hidaya Gateway
"""

import re
import json
from datetime import datetime, timedelta
from typing import Dict, Tuple, Optional


class CardValidator:
    """Validates credit card format and data"""
    
    @staticmethod
    def validate_card_format(card_data: str) -> Tuple[bool, str]:
        """
        Validate card format: cc|mm|yy|cvv
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            parts = card_data.split("|")
            
            if len(parts) != 4:
                return False, "Invalid format. Use: cc|mm|yy|cvv"
            
            cc, mm, yy, cvv = parts
            
            # Validate card number (16 digits)
            if not cc.isdigit() or len(cc) != 16:
                return False, "Card number must be 16 digits"
            
            # Validate month (01-12)
            if not mm.isdigit() or not (1 <= int(mm) <= 12):
                return False, "Month must be between 01-12"
            
            # Validate year (2 digits)
            if not yy.isdigit() or len(yy) != 2:
                return False, "Year must be 2 digits (e.g., 25)"
            
            # Validate CVV (3-4 digits)
            if not cvv.isdigit() or len(cvv) not in [3, 4]:
                return False, "CVV must be 3-4 digits"
            
            return True, "Valid"
        
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    @staticmethod
    def luhn_check(card_number: str) -> bool:
        """
        Validate card number using Luhn algorithm
        """
        try:
            digits = [int(d) for d in card_number]
            checksum = 0
            
            for i, digit in enumerate(reversed(digits)):
                if i % 2 == 1:
                    digit *= 2
                    if digit > 9:
                        digit -= 9
                checksum += digit
            
            return checksum % 10 == 0
        except:
            return False
    
    @staticmethod
    def get_card_type(card_number: str) -> str:
        """
        Determine card type from card number
        """
        card_patterns = {
            "Visa": r"^4[0-9]{12}(?:[0-9]{3})?$",
            "Mastercard": r"^5[1-5][0-9]{14}$",
            "American Express": r"^3[47][0-9]{13}$",
            "Discover": r"^6(?:011|5[0-9]{2})[0-9]{12}$",
            "Diners Club": r"^3(?:0[0-5]|[68][0-9])[0-9]{11}$",
            "JCB": r"^(?:2131|1800|35\d{3})\d{11}$"
        }
        
        for card_type, pattern in card_patterns.items():
            if re.match(pattern, card_number):
                return card_type
        
        return "Unknown"


class ResponseParser:
    """Parses gateway responses to determine card status"""
    
    APPROVED_KEYWORDS = [
        "success", "succeeded", "charged", "approved",
        "completed", "payment_successful", "payment_complete",
        "thank you", "thanks for donation", "successful",
        "order placed", "payment placed", "transaction successful"
    ]
    
    DECLINED_KEYWORDS = [
        "declined", "do not honor", "insufficient funds",
        "invalid card", "expired card", "lost card", "stolen card",
        "pickup card", "fraud", "transaction not allowed",
        "card_not_supported", "generic_decline", "invalid_account",
        "card_velocity_exceeded", "processing_error", "error",
        "failed", "unsuccessful", "transaction declined"
    ]
    
    CCN_KEYWORDS = [
        "incorrect_cvc", "invalid_cvc", "incorrect_zip",
        "invalid_zip", "security_code_invalid", "address_zip_invalid",
        "cvc_check_failed", "zip_check_failed", "card code verification failed",
        "zip code verification failed", "avs", "address verification"
    ]
    
    @classmethod
    def parse_response(cls, response_text: str, response_data: Optional[Dict] = None) -> Tuple[str, str]:
        """
        Parse response to determine card status
        
        Returns:
            Tuple of (status_emoji, status_message)
        """
        response_lower = response_text.lower()
        
        # Check for CCN errors first (most specific)
        for keyword in cls.CCN_KEYWORDS:
            if keyword in response_lower:
                return "⚠️", "CCN - Check Card Details"
        
        # Check for approved keywords
        for keyword in cls.APPROVED_KEYWORDS:
            if keyword in response_lower:
                return "✅", "APPROVED"
        
        # Check for declined keywords
        for keyword in cls.DECLINED_KEYWORDS:
            if keyword in response_lower:
                return "❌", "DECLINED"
        
        # Default
        return "❓", "UNKNOWN"


class RateLimiter:
    """Handles rate limiting and cooldown management"""
    
    def __init__(self):
        self.user_cooldowns = {}
    
    def check_cooldown(self, user_id: int, cooldown_duration: int) -> Tuple[bool, int]:
        """
        Check if user is on cooldown
        
        Returns:
            Tuple of (is_allowed, remaining_seconds)
        """
        current_time = datetime.now()
        
        if user_id not in self.user_cooldowns:
            self.user_cooldowns[user_id] = current_time
            return True, 0
        
        last_used = self.user_cooldowns[user_id]
        time_passed = (current_time - last_used).total_seconds()
        
        if time_passed < cooldown_duration:
            remaining = int(cooldown_duration - time_passed)
            return False, remaining
        
        self.user_cooldowns[user_id] = current_time
        return True, 0
    
    def reset_user_cooldown(self, user_id: int):
        """Reset cooldown for a user"""
        if user_id in self.user_cooldowns:
            del self.user_cooldowns[user_id]


class Logger:
    """Logging utility for bot operations"""
    
    @staticmethod
    def log_card_check(user_id: int, card_bin: str, status: str, response: str):
        """Log card check operation"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = {
            "timestamp": timestamp,
            "user_id": user_id,
            "card_bin": card_bin,
            "status": status,
            "response": response
        }
        return log_entry
    
    @staticmethod
    def format_log_entry(log_entry: Dict) -> str:
        """Format log entry for display"""
        return (
            f"[{log_entry['timestamp']}] "
            f"User: {log_entry['user_id']} | "
            f"BIN: {log_entry['card_bin']} | "
            f"Status: {log_entry['status']}"
        )


class MessageFormatter:
    """Formats bot messages"""
    
    @staticmethod
    def format_card_result(result: Dict) -> str:
        """Format card check result for Telegram"""
        bin_data = result.get("bin", {})
        
        message = (
            "```\n𝗜𝗻𝗳𝗲𝗿𝗻𝗼 | Hidaya Foundation Gateway\n```\n"
            f"*[ϟ] Card* » `{result['cc']}`\n"
            f"*[ϟ] Status* » {result['status']}\n"
            f"*[ϟ] Response* » `{result['response']}`\n"
            f"*[ϟ] Gate* » Hidaya Foundation\n"
            f"━━━━━━━━━━━━━\n"
            f"*[ϟ] BIN* » `{result['cc'][:6]}`\n"
            f"*[ϟ] Scheme* » {bin_data.get('scheme','N/A')}\n"
            f"*[ϟ] Brand* » {bin_data.get('brand','N/A')}\n"
            f"*[ϟ] Type* » {bin_data.get('type','N/A')}\n"
            f"*[ϟ] Bank* » {bin_data.get('bank','N/A')}\n"
            f"*[ϟ] Country* » {bin_data.get('country','N/A')} {bin_data.get('emoji','')}\n"
            f"━━━━━━━━━━━━━\n"
            f"```\n[ϟ] Dev: MR.BOND\n```"
        )
        
        return message
    
    @staticmethod
    def format_error_message(error: str) -> str:
        """Format error message"""
        return f"```\n❌ Error: {error}\n```"
    
    @staticmethod
    def format_cooldown_message(remaining_seconds: int) -> str:
        """Format cooldown message"""
        return f"```\n⏳ Cooldown: Please wait {remaining_seconds} seconds\n```"


class DatabaseHelper:
    """Helper functions for database operations"""
    
    @staticmethod
    def user_exists(cursor, user_id: int) -> bool:
        """Check if user exists"""
        cursor.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
        return cursor.fetchone() is not None
    
    @staticmethod
    def get_user_plan(cursor, user_id: int) -> str:
        """Get user's plan"""
        cursor.execute("SELECT plan FROM users WHERE user_id=?", (user_id,))
        result = cursor.fetchone()
        return result[0] if result else "basic"
    
    @staticmethod
    def is_group_approved(cursor, group_id: int) -> bool:
        """Check if group is approved"""
        cursor.execute("SELECT chat_id FROM approved_groups WHERE chat_id=?", (group_id,))
        return cursor.fetchone() is not None
    
    @staticmethod
    def log_command(cursor, user_id: int, command: str, card_bin: str, status: str):
        """Log command usage"""
        cursor.execute(
            "INSERT INTO command_logs (user_id, command, card_bin, status) VALUES (?, ?, ?, ?)",
            (user_id, command, card_bin, status)
        )


# Export utilities
__all__ = [
    'CardValidator',
    'ResponseParser',
    'RateLimiter',
    'Logger',
    'MessageFormatter',
    'DatabaseHelper'
]
