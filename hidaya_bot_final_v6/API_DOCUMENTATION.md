# API Documentation - Inferno Bot Hidaya Gateway

## Overview

The Inferno Bot Hidaya Gateway API is a REST API built with FastAPI that provides card checking functionality through the Hidaya Foundation gateway.

**Base URL**: `http://localhost:8000`  
**API Version**: 1.0.0  
**Interactive Docs**: `http://localhost:8000/docs`

---

## Quick Start

### 1. Start the API Server
```bash
python server.py
```

The server will start on `http://localhost:8000`

### 2. Test the API
```bash
python test_gateway.py
```

### 3. Access API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Endpoints

### Health Check

#### GET `/`
Root endpoint - Health check

**Response**:
```json
{
  "status": "running",
  "version": "1.0.0",
  "database": "SQLite",
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

#### GET `/health`
Detailed health check with database connection test

**Response**:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "connected",
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

---

## Card Check Endpoints

### POST `/api/check`
Check a single card through Hidaya gateway

**Request**:
```json
{
  "card_data": "4532123456789012|12|25|123",
  "user_id": 123456789,
  "username": "test_user"
}
```

**Parameters**:
- `card_data` (string, required): Card in format `cc|mm|yy|cvv`
  - `cc`: Card number (16 digits)
  - `mm`: Expiry month (01-12)
  - `yy`: Expiry year (2 digits)
  - `cvv`: CVV/CVC (3-4 digits)
- `user_id` (integer, optional): User ID for logging
- `username` (string, optional): Username for logging

**Response**:
```json
{
  "success": true,
  "cc": "4532123456789012",
  "status": "✅ Approved",
  "response": "Payment processed successfully",
  "bin": {
    "scheme": "VISA",
    "brand": "CLASSIC",
    "type": "Debit",
    "bank": "Example Bank",
    "country": "United States",
    "emoji": "🇺🇸"
  },
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

**Status Codes**:
- `200`: Success
- `400`: Invalid card format
- `500`: Server error

**Example cURL**:
```bash
curl -X POST "http://localhost:8000/api/check" \
  -H "Content-Type: application/json" \
  -d '{
    "card_data": "4532123456789012|12|25|123",
    "user_id": 123456789
  }'
```

---

### POST `/api/check/batch`
Check multiple cards in batch

**Request**:
```json
[
  {
    "card_data": "4532123456789012|12|25|123",
    "user_id": 123456789
  },
  {
    "card_data": "5425233010103442|06|25|222",
    "user_id": 123456789
  }
]
```

**Response**:
```json
{
  "success": true,
  "total": 2,
  "processed": 2,
  "results": [
    {
      "success": true,
      "cc": "4532123456789012",
      "status": "✅ Approved",
      "response": "Payment processed successfully",
      "bin": {...}
    },
    {
      "success": true,
      "cc": "5425233010103442",
      "status": "❌ Declined",
      "response": "Card was declined",
      "bin": {...}
    }
  ],
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

---

## User Management Endpoints

### POST `/api/users/register`
Register a new user

**Request**:
```json
{
  "user_id": 123456789,
  "username": "john_doe",
  "plan": "premium"
}
```

**Parameters**:
- `user_id` (integer, required): Unique user ID
- `username` (string, required): Username
- `plan` (string, optional): User plan (default: "basic")
  - Valid values: `basic`, `premium`, `v1`, `v2`, `v3`, `custom`, `lifetime`

**Response**:
```json
{
  "success": true,
  "message": "User registered successfully",
  "user_id": 123456789
}
```

**Status Codes**:
- `200`: Success
- `400`: User already exists
- `500`: Server error

**Example cURL**:
```bash
curl -X POST "http://localhost:8000/api/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 123456789,
    "username": "john_doe",
    "plan": "premium"
  }'
```

---

### GET `/api/users/{user_id}`
Get user information

**Parameters**:
- `user_id` (integer, path): User ID

**Response**:
```json
{
  "success": true,
  "user": {
    "user_id": 123456789,
    "username": "john_doe",
    "plan": "premium",
    "created_at": "2026-05-18T10:50:00.000000"
  }
}
```

**Status Codes**:
- `200`: Success
- `404`: User not found
- `500`: Server error

**Example cURL**:
```bash
curl "http://localhost:8000/api/users/123456789"
```

---

### PUT `/api/users/{user_id}/plan`
Update user plan

**Parameters**:
- `user_id` (integer, path): User ID
- `plan` (string, query): New plan

**Response**:
```json
{
  "success": true,
  "message": "User plan updated to premium",
  "user_id": 123456789
}
```

**Status Codes**:
- `200`: Success
- `400`: Invalid plan
- `404`: User not found
- `500`: Server error

**Example cURL**:
```bash
curl -X PUT "http://localhost:8000/api/users/123456789/plan?plan=premium"
```

---

## Statistics Endpoints

### GET `/api/stats`
Get API statistics

**Response**:
```json
{
  "success": true,
  "statistics": {
    "total_users": 42,
    "users_by_plan": {
      "basic": 30,
      "premium": 10,
      "v1": 2
    },
    "total_api_calls": 1250,
    "calls_by_status": {
      "✅ Approved": 500,
      "❌ Declined": 600,
      "⚠️ CCN": 150
    },
    "timestamp": "2026-05-18T10:50:00.000000"
  }
}
```

**Example cURL**:
```bash
curl "http://localhost:8000/api/stats"
```

---

### GET `/api/logs`
Get recent API logs

**Parameters**:
- `limit` (integer, query, optional): Number of logs to retrieve (default: 100)

**Response**:
```json
{
  "success": true,
  "total": 5,
  "logs": [
    {
      "id": 1,
      "user_id": 123456789,
      "endpoint": "/api/check",
      "card_bin": "453212",
      "status": "✅ Approved",
      "timestamp": "2026-05-18T10:50:00.000000"
    },
    ...
  ]
}
```

**Example cURL**:
```bash
curl "http://localhost:8000/api/logs?limit=50"
```

---

## Validation Endpoints

### POST `/api/validate/card`
Validate card format without processing

**Request**:
```json
{
  "card_data": "4532123456789012|12|25|123"
}
```

**Response**:
```json
{
  "success": true,
  "valid": true,
  "card_type": "Visa",
  "luhn_check": true,
  "message": "Card format is valid"
}
```

**Status Codes**:
- `200`: Success
- `500`: Server error

**Example cURL**:
```bash
curl -X POST "http://localhost:8000/api/validate/card" \
  -H "Content-Type: application/json" \
  -d '{"card_data": "4532123456789012|12|25|123"}'
```

---

## Response Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 404 | Not Found (resource doesn't exist) |
| 500 | Internal Server Error |

---

## Card Status Meanings

| Status | Emoji | Meaning |
|--------|-------|---------|
| Approved | ✅ | Card passed validation |
| Declined | ❌ | Card was declined |
| CCN | ⚠️ | Card details verification failed |
| Unknown | ❓ | Unable to determine status |

---

## Card Format

All card data should be in the format: `cc|mm|yy|cvv`

**Example**: `4532123456789012|12|25|123`

**Components**:
- **cc** (16 digits): Credit card number
- **mm** (2 digits): Expiry month (01-12)
- **yy** (2 digits): Expiry year (e.g., 25 for 2025)
- **cvv** (3-4 digits): CVV/CVC security code

---

## Error Handling

### Invalid Card Format
```json
{
  "success": false,
  "error": "Card number must be 16 digits",
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

### User Not Found
```json
{
  "success": false,
  "error": "User not found",
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

### Server Error
```json
{
  "success": false,
  "error": "Internal server error",
  "timestamp": "2026-05-18T10:50:00.000000"
}
```

---

## Rate Limiting

Currently, there is no built-in rate limiting. However, the gateway itself has natural delays due to Selenium automation.

**Recommended**:
- Add 2-5 second delay between requests
- Use batch endpoint for multiple cards
- Implement client-side rate limiting

---

## Authentication

Currently, the API does not require authentication. For production use, consider adding:
- API key authentication
- JWT tokens
- OAuth2

---

## CORS

CORS is not enabled by default. To enable it, add to `server.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Examples

### Python Example
```python
import requests

API_URL = "http://localhost:8000"

# Check a card
response = requests.post(
    f"{API_URL}/api/check",
    json={
        "card_data": "4532123456789012|12|25|123",
        "user_id": 123456789
    }
)

result = response.json()
print(f"Status: {result['status']}")
print(f"Response: {result['response']}")
```

### JavaScript Example
```javascript
const API_URL = "http://localhost:8000";

// Check a card
const response = await fetch(`${API_URL}/api/check`, {
  method: "POST",
  headers: {
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    card_data: "4532123456789012|12|25|123",
    user_id: 123456789
  })
});

const result = await response.json();
console.log(`Status: ${result.status}`);
console.log(`Response: ${result.response}`);
```

### cURL Example
```bash
# Check a card
curl -X POST "http://localhost:8000/api/check" \
  -H "Content-Type: application/json" \
  -d '{
    "card_data": "4532123456789012|12|25|123",
    "user_id": 123456789
  }'

# Register a user
curl -X POST "http://localhost:8000/api/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 123456789,
    "username": "john_doe",
    "plan": "premium"
  }'

# Get statistics
curl "http://localhost:8000/api/stats"
```

---

## Deployment

### Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y chromium-browser

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "server.py"]
```

### Gunicorn (Production)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 server:app
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name api.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Support

For issues or questions:
1. Check the README.md file
2. Review error messages carefully
3. Check server logs
4. Test with curl first

---

**Last Updated**: May 2026  
**Version**: 1.0.0
