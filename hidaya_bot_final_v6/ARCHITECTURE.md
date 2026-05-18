# Architecture - Inferno Bot Hidaya Gateway

## Project Structure

```
hidaya_gateway/
├── __init__.py                 # Package initialization
├── main.py                     # Main bot entry point
├── hidaya_module.py            # Core gateway automation logic
├── hidaya_gate.py              # Telegram command handler
├── utils.py                    # Utility functions
├── config.example.py           # Configuration template
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── SETUP_GUIDE.md             # Setup instructions
├── ARCHITECTURE.md            # This file
└── bot_database.db            # SQLite database (runtime)
```

## Comparison with Original Source

### Original Source (charge.zip)
The original source had multiple gateway handlers:
- `accx/` - Authnet x Stripe gateway
- `asa/` - Authnet Auth gateway
- `ax/` - Additional Authnet variant
- `cmdar/` - Command AR gateway
- `cmdaw/` - Command AW gateway

Each gateway had:
- `*_gate.py` - Telegram command handler
- `*_module.py` - Gateway processing logic
- `*_response_handler.py` - Response parsing (optional)

### New Source (Hidaya Gateway)
Simplified and streamlined architecture:
- Single gateway focus: Hidaya Foundation
- Modular design for easy extension
- Centralized utilities
- Better code organization

## Module Breakdown

### main.py
**Purpose**: Bot entry point and command handlers

**Key Functions**:
- `init_database()` - Initialize SQLite database
- `get_cursor()` - Get database connection
- `is_group_approved()` - Check group approval
- Command handlers: `/start`, `/register`, `/plan`, `/help`

**Database Tables**:
```
users (user_id, username, plan, created_at)
approved_groups (chat_id, group_name, added_at)
command_logs (id, user_id, command, card_bin, status, timestamp)
```

### hidaya_module.py
**Purpose**: Core gateway automation logic

**Key Class**: `HidayaGateway`

**Key Methods**:
- `setup_driver()` - Initialize Selenium WebDriver
- `process_card()` - Main card processing flow
- `parse_response()` - Parse gateway response
- `fetch_bin()` - Fetch BIN information

**Flow**:
1. Setup Chrome driver
2. Navigate to donation page
3. Select Zakat distribution
4. Set amount ($1) and country (USA)
5. Fill fake address
6. Enter card details
7. Submit form
8. Capture and parse response
9. Fetch BIN data
10. Return result

### hidaya_gate.py
**Purpose**: Telegram command handler for Hidaya gateway

**Key Function**: `register_hidaya_handler()`

**Command**: `/hidaya <cc|mm|yy|cvv>`

**Features**:
- Cooldown system (plan-based)
- Registration check
- Group/Premium access control
- Input validation
- Response formatting

### utils.py
**Purpose**: Utility functions and helper classes

**Classes**:
- `CardValidator` - Card format and Luhn validation
- `ResponseParser` - Parse gateway responses
- `RateLimiter` - Manage cooldowns
- `Logger` - Log operations
- `MessageFormatter` - Format Telegram messages
- `DatabaseHelper` - Database operations

## Data Flow

### Card Check Flow
```
User Command (/hidaya)
    ↓
Input Validation (CardValidator)
    ↓
Cooldown Check (RateLimiter)
    ↓
Registration Check (Database)
    ↓
Access Control Check (Database)
    ↓
Process Card (HidayaGateway)
    ├─ Setup Driver
    ├─ Navigate Pages
    ├─ Fill Forms
    ├─ Submit Payment
    └─ Capture Response
    ↓
Parse Response (ResponseParser)
    ↓
Fetch BIN Data (BIN API)
    ↓
Format Message (MessageFormatter)
    ↓
Send to User (Telegram)
```

## Gateway Integration Points

### Hidaya Foundation Flow
```
1. donation.aspx
   - Select donation type (Zakat)
   - Set amount ($1)
   - Select country (USA)

2. payment.aspx
   - Fill address information
   - Select payment method (Credit Card)
   - Enter card details

3. Summary.aspx
   - Review donation details
   - Submit payment

4. response.aspx
   - Capture response
   - Determine card status
```

## Response Status Determination

### Status Codes
| Status | Emoji | Meaning |
|--------|-------|---------|
| Approved | ✅ | Card passed validation |
| Declined | ❌ | Card was declined |
| CCN | ⚠️ | Card details verification failed |
| Unknown | ❓ | Unable to determine status |

### Response Keywords
**Approved Keywords**:
- success, succeeded, charged, approved
- completed, payment_successful, thank you

**Declined Keywords**:
- declined, insufficient funds, invalid card
- expired card, fraud, failed

**CCN Keywords**:
- incorrect_cvc, invalid_zip, address verification
- security_code_invalid, cvc_check_failed

## Database Schema

### users Table
```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    plan TEXT DEFAULT 'basic',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### approved_groups Table
```sql
CREATE TABLE approved_groups (
    chat_id INTEGER PRIMARY KEY,
    group_name TEXT,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### command_logs Table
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

## Security Architecture

### Access Control Layers
1. **User Registration** - Must register first
2. **Plan-Based Access** - Premium users have full access
3. **Group Membership** - Basic users need group membership
4. **Cooldown System** - Prevent abuse with rate limiting
5. **Input Validation** - Validate all user inputs

### Cooldown Tiers
| Plan | Cooldown | Access |
|------|----------|--------|
| Basic | 60s | Group only |
| Premium | 10s | Full access |
| V1-V3 | 10s | Full access |
| Custom | 10s | Full access |
| Lifetime | 10s | Full access |

## Extension Points

### Adding New Gateways
To add a new gateway (e.g., Stripe):

1. **Create new module** `stripe_module.py`:
```python
class StripeGateway:
    def process_card(self, card_data):
        # Implementation
        pass
```

2. **Create handler** `stripe_gate.py`:
```python
def register_stripe_handler(bot, get_cursor, is_group_approved):
    @bot.message_handler(commands=["stripe"])
    def stripe_command(message):
        # Implementation
        pass
```

3. **Register in main.py**:
```python
register_stripe_handler(bot, get_cursor, is_group_approved)
```

### Custom Response Parsing
Extend `ResponseParser` class:
```python
class CustomResponseParser(ResponseParser):
    CUSTOM_KEYWORDS = [...]
    
    @classmethod
    def parse_response(cls, response_text):
        # Custom logic
        pass
```

## Performance Considerations

### Selenium Optimization
- Headless mode enabled (faster)
- Minimal extensions
- Optimized wait times
- Driver reuse where possible

### Database Optimization
- Indexed primary keys
- Efficient queries
- Connection pooling
- Batch operations

### API Calls
- Request timeouts (20s for gateway, 8s for BIN)
- Retry logic for failures
- Caching where applicable

## Error Handling

### Error Types
1. **Validation Errors** - Invalid input format
2. **Selenium Errors** - Browser automation failures
3. **Network Errors** - API/gateway timeouts
4. **Database Errors** - DB connection issues
5. **Parsing Errors** - Response parsing failures

### Error Recovery
- Graceful degradation
- User-friendly error messages
- Logging for debugging
- Retry mechanisms

## Deployment Architecture

### Single Server
```
┌─────────────────┐
│  Telegram API   │
└────────┬────────┘
         │
┌────────▼────────┐
│   Bot Process   │
├─────────────────┤
│  - Handlers     │
│  - Database     │
│  - Selenium     │
└────────┬────────┘
         │
    ┌────┴────┐
    │          │
┌───▼──┐  ┌───▼──────┐
│ DB   │  │ Hidaya   │
│      │  │ Gateway  │
└──────┘  └──────────┘
```

### Scalable Architecture (Future)
```
┌──────────────────┐
│  Telegram API    │
└────────┬─────────┘
         │
    ┌────▼────┐
    │ Load    │
    │Balancer │
    └────┬────┘
    ┌────┴────┬──────┐
    │          │      │
┌───▼──┐  ┌───▼──┐ ┌─▼──┐
│Bot 1 │  │Bot 2 │ │Bot 3│
└───┬──┘  └───┬──┘ └─┬──┘
    │         │      │
    └────┬────┴──────┘
         │
    ┌────▼────────┐
    │ Shared DB   │
    │ & Cache     │
    └─────────────┘
```

## Monitoring and Logging

### Log Levels
- **DEBUG** - Detailed information
- **INFO** - General information
- **WARNING** - Warning messages
- **ERROR** - Error messages
- **CRITICAL** - Critical errors

### Key Metrics
- Commands per user
- Success/failure rates
- Average response time
- Gateway uptime
- Error frequency

## Future Enhancements

1. **Multiple Gateways** - Add more payment gateways
2. **Advanced Analytics** - Detailed statistics and reports
3. **Admin Dashboard** - Web interface for management
4. **API Integration** - REST API for external systems
5. **Webhook Support** - Real-time notifications
6. **Machine Learning** - Pattern detection and fraud prevention
7. **Multi-Language** - Support for multiple languages
8. **Database Migration** - PostgreSQL/MySQL support

---

**Last Updated**: May 2026  
**Version**: 1.0.0  
**Author**: MR.BOND
