"""
Configuration Template for Inferno Bot - Hidaya Gateway
Copy this file to config.py and fill in your settings
"""

# ==========================================
# TELEGRAM BOT CONFIGURATION
# ==========================================

# Your Telegram Bot Token (get from @BotFather)
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# Bot username (optional, for logging)
BOT_USERNAME = "your_bot_username"

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

# SQLite database path
DB_PATH = "bot_database.db"

# ==========================================
# GATEWAY CONFIGURATION
# ==========================================

# Hidaya Gateway settings
HIDAYA_GATEWAY = {
    "base_url": "https://donation.hidaya.org",
    "donation_url": "https://donation.hidaya.org/donation.aspx",
    "payment_url": "https://donation.hidaya.org/payment.aspx",
    "summary_url": "https://donation.hidaya.org/Summary.aspx",
    "response_url": "https://donation.hidaya.org/response.aspx",
    "timeout": 20  # seconds
}

# ==========================================
# SELENIUM CONFIGURATION
# ==========================================

# Chrome/Chromium options
SELENIUM_OPTIONS = {
    "headless": True,  # Run browser in headless mode
    "no_sandbox": True,
    "disable_dev_shm_usage": True,
    "disable_automation": True,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# ==========================================
# COOLDOWN CONFIGURATION
# ==========================================

# Cooldown times in seconds
COOLDOWNS = {
    "basic": 60,      # Basic plan users
    "premium": 10,    # Premium users
    "v1": 10,         # V1 plan
    "v2": 10,         # V2 plan
    "v3": 10,         # V3 plan
    "custom": 10,     # Custom plan
    "lifetime": 10    # Lifetime plan
}

# ==========================================
# FAKE ADDRESS DATA
# ==========================================

# Fake address used for donations
FAKE_ADDRESS = {
    "first_name": "John",
    "last_name": "Donor",
    "email": "donor@example.com",
    "address": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "US"
}

# ==========================================
# DONATION SETTINGS
# ==========================================

# Default donation settings
DONATION_SETTINGS = {
    "amount": "1",           # $1 for testing
    "country": "US",         # USA
    "donation_type": "Zakat" # Zakat Distribution
}

# ==========================================
# BIN LOOKUP CONFIGURATION
# ==========================================

# BIN lookup API
BIN_API = {
    "url": "https://bins.antipublic.cc/bins/{bin}",
    "timeout": 8
}

# ==========================================
# LOGGING CONFIGURATION
# ==========================================

# Logging settings
LOGGING = {
    "enabled": True,
    "log_file": "bot.log",
    "log_level": "INFO",  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    "log_format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
}

# ==========================================
# ADMIN CONFIGURATION
# ==========================================

# Admin user IDs (Telegram user IDs)
ADMIN_IDS = [
    # Add your Telegram user ID here
    # 123456789,
]

# ==========================================
# RESPONSE KEYWORDS
# ==========================================

# Keywords for response parsing
RESPONSE_KEYWORDS = {
    "approved": [
        "success", "succeeded", "charged", "approved",
        "completed", "payment_successful", "thank you"
    ],
    "declined": [
        "declined", "do not honor", "insufficient funds",
        "invalid card", "expired card", "fraud", "failed"
    ],
    "ccn": [
        "incorrect_cvc", "invalid_cvc", "incorrect_zip",
        "invalid_zip", "security_code_invalid", "cvc_check_failed"
    ]
}

# ==========================================
# FEATURE FLAGS
# ==========================================

# Enable/disable features
FEATURES = {
    "bin_lookup": True,           # Enable BIN lookup
    "response_logging": True,     # Log all responses
    "user_registration": True,    # Require user registration
    "group_check": True,          # Check group membership for basic users
    "cooldown_system": True       # Enable cooldown system
}
