# Setup Guide - Inferno Bot Hidaya Gateway

## Quick Start (5 minutes)

### Step 1: Install Dependencies
```bash
cd hidaya_gateway
pip install -r requirements.txt
```

### Step 2: Get Telegram Bot Token
1. Open Telegram and search for **@BotFather**
2. Send `/start`
3. Send `/newbot`
4. Follow the prompts to create a new bot
5. Copy the token provided

### Step 3: Configure Bot
Edit `main.py` and replace:
```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
```
With your actual token.

### Step 4: Run Bot
```bash
python main.py
```

The bot should now be running and responding to Telegram commands.

---

## Detailed Setup

### Prerequisites Check

**Python Version:**
```bash
python --version  # Should be 3.8 or higher
```

**Chrome/Chromium:**
```bash
which chromium-browser  # or google-chrome
```
If not installed:
```bash
sudo apt-get install chromium-browser
```

### Installation Steps

#### 1. Clone/Download Project
```bash
git clone <repository-url>
cd hidaya_gateway
```

#### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- `pyTelegramBotAPI` - Telegram bot framework
- `selenium` - Web automation
- `requests` - HTTP requests
- `webdriver-manager` - Chrome driver management

#### 4. Create Configuration File
```bash
cp config.example.py config.py
```

Edit `config.py` with your settings:
- Bot token
- Database path
- Cooldown times
- Fake address data

#### 5. Update main.py
Replace the bot token in `main.py`:
```python
BOT_TOKEN = "YOUR_ACTUAL_BOT_TOKEN"
```

#### 6. Test the Bot
```bash
python main.py
```

You should see:
```
Initializing database...
Starting Inferno Bot - Hidaya Gateway Version...
Bot Token: 123456789...
Bot is running. Press Ctrl+C to stop.
```

---

## Testing the Bot

### 1. Start the Bot
```bash
python main.py
```

### 2. Open Telegram
Search for your bot by username and start a conversation.

### 3. Test Commands

**Register:**
```
/register
```
Expected response: "✅ Registration successful!"

**Check Plan:**
```
/plan
```
Expected response: Shows your current plan

**View Help:**
```
/help
```
Expected response: Shows all available commands

**Test Card Check:**
```
/hidaya 4532123456789012|12|25|123
```
Expected response: Card check result with status

---

## Configuration Options

### Modify Cooldown Times

Edit `hidaya_gate.py`:
```python
# For premium users
cooldown_duration = 10  # seconds

# For basic users
cooldown_duration = 60  # seconds
```

### Change Fake Address

Edit `hidaya_module.py` in `process_card()` method:
```python
first_name_inputs[0].send_keys("John")  # Change name
email_inputs[0].send_keys("donor@example.com")  # Change email
# ... modify other fields as needed
```

### Add Approved Groups

1. Get your group's chat ID
2. Add to database:
```python
cursor.execute(
    "INSERT INTO approved_groups (chat_id, group_name) VALUES (?, ?)",
    (-1001234567890, "Your Group Name")
)
conn.commit()
```

### Enable Logging

Edit `main.py`:
```python
import logging

logging.basicConfig(
    filename='bot.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

---

## Troubleshooting

### Issue: "Bot not responding"

**Solution:**
1. Check bot token is correct
2. Ensure bot is running: `python main.py`
3. Restart bot if needed
4. Check Telegram bot settings in @BotFather

### Issue: "Selenium timeout error"

**Solution:**
1. Ensure Chrome is installed
2. Increase timeout in `hidaya_module.py`:
   ```python
   wait = WebDriverWait(driver, 15)  # Increase from 10
   ```
3. Check internet connection
4. Verify hidaya.org is accessible

### Issue: "Database locked error"

**Solution:**
1. Stop the bot
2. Delete `bot_database.db`
3. Restart bot (database will be recreated)

### Issue: "Module not found" error

**Solution:**
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Issue: "Chrome driver not found"

**Solution:**
```bash
pip install --upgrade webdriver-manager
python -c "from webdriver_manager.chrome import ChromeDriverManager; ChromeDriverManager().install()"
```

---

## Advanced Configuration

### Using Environment Variables

Create `.env` file:
```
BOT_TOKEN=your_token_here
DB_PATH=/path/to/database.db
```

Update `main.py`:
```python
import os
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_PATH = os.getenv("DB_PATH", "bot_database.db")
```

### Running as Background Service

Create `bot.service`:
```ini
[Unit]
Description=Inferno Bot - Hidaya Gateway
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/hidaya_gateway
ExecStart=/usr/bin/python3 /home/ubuntu/hidaya_gateway/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Install service:
```bash
sudo cp bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable bot.service
sudo systemctl start bot.service
```

Check status:
```bash
sudo systemctl status bot.service
```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y chromium-browser

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t inferno-bot .
docker run -d --name inferno-bot inferno-bot
```

---

## Database Management

### Backup Database
```bash
cp bot_database.db bot_database.db.backup
```

### Reset Database
```bash
rm bot_database.db
python main.py  # Will recreate database
```

### View Database Contents
```python
import sqlite3

conn = sqlite3.connect('bot_database.db')
cursor = conn.cursor()

# View all users
cursor.execute("SELECT * FROM users")
print(cursor.fetchall())

# View all groups
cursor.execute("SELECT * FROM approved_groups")
print(cursor.fetchall())

conn.close()
```

---

## Security Best Practices

1. **Never commit bot token** to version control
2. **Use environment variables** for sensitive data
3. **Validate all inputs** before processing
4. **Implement rate limiting** to prevent abuse
5. **Log all transactions** for audit purposes
6. **Use HTTPS** for all external API calls
7. **Sanitize card data** in logs
8. **Restrict admin commands** to authorized users
9. **Use strong database passwords** if using remote DB
10. **Keep dependencies updated**

---

## Performance Optimization

### Reduce Memory Usage
```python
# In hidaya_module.py
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--disable-extensions")
```

### Faster Card Checks
```python
# Reduce timeout
wait = WebDriverWait(driver, 5)  # Faster but may timeout

# Parallel processing (if using multiple gateways)
from concurrent.futures import ThreadPoolExecutor
executor = ThreadPoolExecutor(max_workers=3)
```

### Database Optimization
```python
# Add indexes
cursor.execute("CREATE INDEX idx_user_id ON users(user_id)")
cursor.execute("CREATE INDEX idx_chat_id ON approved_groups(chat_id)")
conn.commit()
```

---

## Support

For issues or questions:
1. Check the README.md file
2. Review error messages carefully
3. Check bot logs: `tail -f bot.log`
4. Verify all dependencies are installed
5. Test with a simple card first

---

## Next Steps

After successful setup:

1. **Add users to database** - Register users via `/register`
2. **Create approved groups** - Add group IDs for basic users
3. **Set user plans** - Update user plans in database
4. **Monitor logs** - Keep track of bot activity
5. **Update regularly** - Keep dependencies and code updated

---

**Last Updated**: May 2026  
**Version**: 1.0.0
