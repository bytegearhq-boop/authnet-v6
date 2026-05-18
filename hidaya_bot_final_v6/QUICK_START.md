# Quick Start - Inferno Bot Hidaya Gateway

## 5-Minute Setup

### Step 1: Install Dependencies
```bash
cd hidaya_gateway
pip install -r requirements.txt
```

### Step 2: Run the API Server
```bash
python server.py
```

You should see:
```
Starting Inferno Bot - Hidaya Gateway API Server...
API Documentation: http://localhost:8000/docs
Alternative Docs: http://localhost:8000/redoc
```

### Step 3: Test the API (in another terminal)
```bash
python test_gateway.py
```

### Step 4: Access API Documentation
Open your browser and go to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Testing the Gateway

### Using cURL

**Register a user:**
```bash
curl -X POST "http://localhost:8000/api/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 123456789,
    "username": "test_user",
    "plan": "premium"
  }'
```

**Check a card:**
```bash
curl -X POST "http://localhost:8000/api/check" \
  -H "Content-Type: application/json" \
  -d '{
    "card_data": "4532123456789012|12|25|123",
    "user_id": 123456789
  }'
```

**Get statistics:**
```bash
curl "http://localhost:8000/api/stats"
```

### Using Python

```python
import requests

# Check a card
response = requests.post(
    "http://localhost:8000/api/check",
    json={
        "card_data": "4532123456789012|12|25|123",
        "user_id": 123456789
    }
)

print(response.json())
```

### Using the Interactive Docs

1. Go to http://localhost:8000/docs
2. Click on any endpoint
3. Click "Try it out"
4. Fill in the parameters
5. Click "Execute"

---

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| POST | `/api/check` | Check a single card |
| POST | `/api/check/batch` | Check multiple cards |
| POST | `/api/users/register` | Register a user |
| GET | `/api/users/{user_id}` | Get user info |
| PUT | `/api/users/{user_id}/plan` | Update user plan |
| GET | `/api/stats` | Get statistics |
| GET | `/api/logs` | Get API logs |
| POST | `/api/validate/card` | Validate card format |

---

## Card Format

Format: `cc|mm|yy|cvv`

Example: `4532123456789012|12|25|123`

- **cc**: Card number (16 digits)
- **mm**: Expiry month (01-12)
- **yy**: Expiry year (2 digits)
- **cvv**: CVV/CVC (3-4 digits)

---

## Response Status

- ✅ **Approved**: Card passed validation
- ❌ **Declined**: Card was declined
- ⚠️ **CCN**: Card details verification failed
- ❓ **Unknown**: Unable to determine status

---

## Troubleshooting

### API not starting?
```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill the process using port 8000
kill -9 <PID>

# Try again
python server.py
```

### Module not found error?
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Chrome driver error?
```bash
pip install --upgrade webdriver-manager
```

---

## Next Steps

1. Read the full API documentation: `API_DOCUMENTATION.md`
2. Check the setup guide: `SETUP_GUIDE.md`
3. Review the architecture: `ARCHITECTURE.md`
4. Configure the bot: `config.example.py`
5. Run the Telegram bot: `python main.py`

---

## Support

For detailed information, see:
- README.md - Project overview
- SETUP_GUIDE.md - Detailed setup instructions
- API_DOCUMENTATION.md - Complete API reference
- ARCHITECTURE.md - System architecture

---

**Last Updated**: May 2026
