"""
Configuration file for Inferno Bot - Hidaya Gateway
Optimized for Railway.app
"""

import os

# Bot Token from @BotFather (Set this in Railway Variables)
BOT_TOKEN = os.getenv("BOT_TOKEN", "8939617689:AAFTvo-PXrUY9cU11RrVR4Uc7cjd6nzy1Qg")

# Admin/Owner Configuration (Set these in Railway Variables)
ADMIN_ID = int(os.getenv("ADMIN_ID", "8086145855"))
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "@akatsuki_zen")

# API Configuration
# Railway automatically provides a PORT environment variable
API_HOST = "0.0.0.0"
API_PORT = int(os.getenv("PORT", "8000"))
API_BASE_URL = os.getenv("API_BASE_URL", f"http://localhost:{API_PORT}")

# Gateway Settings
DEFAULT_AMOUNT = 1
DEFAULT_PROJECT = "40"  # Zakat Distribution
DEFAULT_COUNTRY = "US"

# Cooldown Settings (in seconds)
COOLDOWN_BASIC = 60
COOLDOWN_PREMIUM = 0

# Database Settings
# Note: Railway's ephemeral storage will reset the DB on restart.
# For persistent storage, you should use a Railway Volume or external DB.
DB_PATH = os.getenv("DB_PATH", "bot_database.db")

# BIN API Settings
BIN_API_URL = "https://bins.antipublic.cc/bins/"
