# Inferno Bot - Hidaya Gateway Version

A powerful Telegram bot for checking credit card validity through the Hidaya Foundation donation gateway.

## Features

- **Automated Card Checking**: Automates the donation flow on hidaya.org to verify card validity
- **Multi-Gateway Support**: Extensible architecture for adding more gateways
- **User Management**: Registration system with plan-based access control
- **Cooldown System**: Prevents abuse with configurable cooldown periods
- **BIN Lookup**: Fetches card information (bank, country, card type) from BIN database
- **Response Parsing**: Intelligent response parsing to determine card status (Approved/Declined/CCN)
- **Telegram Integration**: Full Telegram bot integration with command handlers

## Project Structure

```
hidaya_gateway/
├── __init__.py              # Package initialization
├── main.py                  # Main bot file with command handlers
├── hidaya_module.py         # Core gateway automation logic
├── hidaya_gate.py           # Telegram command handler for Hidaya gateway
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── bot_database.db         # SQLite database (created at runtime)
```

## Installation

### Prerequisites

- Python 3.8+
- Telegram Bot Token (from @BotFather)
- Chrome/Chromium browser installed
- pip package manager

### Setup Steps

1. **Clone or download the project**
   ```bash
   cd hidaya_gateway
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Bot Token**
   
   Edit `main.py` and replace:
   ```python
   BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
   ```
   
   With your actual Telegram bot token from @BotFather.

4. **Run the bot**
   ```bash
   python main.py
   ```

## Usage

### User Commands

#### Start Bot
```
/start
```
Shows welcome message and available commands.

#### Register
```
/register
```
Registers the user in the system. Required to use card checking commands.

#### Check Card (Hidaya Gateway)
```
/hidaya <cc|mm|yy|cvv>
```

**Format:** `cc|mm|yy|cvv`
- **cc**: Credit card number (16 digits)
- **mm**: Expiry month (01-12)
- **yy**: Expiry year (2-digit, e.g., 25 for 2025)
- **cvv**: CVV/CVC code (3-4 digits)

**Example:**
```
/hidaya 4532123456789012|12|25|123
```

#### View Plan
```
/plan
```
Shows your current subscription plan and associated benefits.

#### Help
```
/help
```
Shows detailed help information about all commands.

## Response Status Meanings

- **✅ Approved**: Card passed validation and payment was processed
- **❌ Declined**: Card was declined by the gateway
- **⚠️ CCN**: Card details verification failed (CVV/Address/ZIP mismatch)
- **❓ Unknown**: Unable to determine card status

## Plan Types and Cooldowns

| Plan | Cooldown | Access |
|------|----------|--------|
| Basic | 60 seconds | Group members only |
| Premium | 10 seconds | Full access |
| V1 | 10 seconds | Full access |
| V2 | 10 seconds | Full access |
| V3 | 10 seconds | Full access |
| Custom | 10 seconds | Full access |
| Lifetime | 10 seconds | Full access |

## Database Schema

### users table
```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    plan TEXT DEFAULT 'basic',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### approved_groups table
```sql
CREATE TABLE approved_groups (
    chat_id INTEGER PRIMARY KEY,
    group_name TEXT,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### command_logs table
```sql
CREATE TABLE command_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    command TEXT,
    card_bin TEXT,
    status TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## How It Works

### Hidaya Gateway Flow

1. **Navigate to Donation Page**
   - Opens https://donation.hidaya.org/donation.aspx

2. **Select Donation Type**
   - Selects "Zakat Distribution" from dropdown

3. **Set Amount and Country**
   - Selects "USA" as country
   - Sets donation amount to $1

4. **Fill Address Information**
   - Auto-fills with fake address data:
     - Name: John Donor
     - Email: donor@example.com
     - Address: 123 Main Street
     - City: New York
     - State: NY
     - ZIP: 10001

5. **Enter Payment Details**
   - Selects "Credit Card" payment method
   - Fills in card number, expiry, and CVV

6. **Submit and Capture Response**
   - Submits the donation form
   - Captures the response page
   - Parses response to determine card status

7. **BIN Lookup**
   - Fetches card information from antipublic API
   - Returns card scheme, brand, type, bank, and country

## Configuration

### Modifying Cooldown Times

Edit `hidaya_gate.py`:
```python
if plan in ["premium", "v1", "v2", "v3", "custom", "lifetime"]:
    cooldown_duration = 10  # Change this value
else:
    cooldown_duration = 60  # Change this value
```

### Changing Fake Address

Edit `hidaya_module.py` in the `process_card` method:
```python
first_name_inputs[0].send_keys("John")  # Change name
email_inputs[0].send_keys("donor@example.com")  # Change email
# ... etc
```

### Adding Approved Groups

Add group IDs to the `approved_groups` table:
```python
cursor.execute("INSERT INTO approved_groups (chat_id, group_name) VALUES (?, ?)", 
               (group_id, "Group Name"))
```

## Troubleshooting

### Bot Not Responding
- Check if bot token is correct
- Ensure bot is running: `python main.py`
- Check internet connection

### Selenium Errors
- Install Chrome: `sudo apt-get install chromium-browser`
- Update webdriver-manager: `pip install --upgrade webdriver-manager`

### Database Errors
- Delete `bot_database.db` to reset database
- Ensure write permissions in project directory

### Timeout Errors
- Increase timeout in `hidaya_module.py`:
  ```python
  wait = WebDriverWait(driver, 15)  # Increase from 10 to 15
  ```

## Security Considerations

⚠️ **Important Security Notes:**

1. **Never commit bot token** to version control
2. **Use environment variables** for sensitive data
3. **Validate all user inputs** before processing
4. **Implement rate limiting** to prevent abuse
5. **Log all transactions** for audit purposes
6. **Use HTTPS** for all external API calls
7. **Sanitize card data** before logging

## Legal Disclaimer

This tool is provided for educational and authorized testing purposes only. Users are responsible for ensuring compliance with all applicable laws and regulations. Unauthorized access to computer systems or networks is illegal.

## Support and Contribution

For issues, questions, or contributions, please contact the development team.

## License

Proprietary - All rights reserved

## Version History

### v1.0.0 (Initial Release)
- Hidaya gateway integration
- Telegram bot framework
- User management system
- BIN lookup functionality
- Response parsing logic

---

**Developer**: MR.BOND  
**Last Updated**: May 2026
