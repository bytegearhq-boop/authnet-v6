"""
Inferno Bot - Hidaya Gateway Version
Main bot file that integrates all handlers and database management
"""

import telebot
from telebot import types
import sqlite3
import os
import time
import re
import io
from hidaya_gate import register_hidaya_handler
from config import BOT_TOKEN, ADMIN_ID, OWNER_USERNAME, DB_PATH
from hidaya_fast_module import process_hidaya_fast as process_hidaya_card

# Initialize bot
bot = telebot.TeleBot(BOT_TOKEN)


def get_db_connection():
    """Get database connection with timeout for 'database is locked' issues"""
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize SQLite database with required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Enable WAL mode for better concurrency
    cursor.execute("PRAGMA journal_mode=WAL")
    
    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            plan TEXT DEFAULT 'basic',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Command logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            command TEXT,
            card_bin TEXT,
            status TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


def get_cursor():
    """Get database cursor connection (Compatibility wrapper)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    return cursor, conn


def is_group_approved(chat_id):
    """Check if a group is approved (Now returns True by default as requested)"""
    return True


# Register handlers
register_hidaya_handler(bot, get_cursor, is_group_approved)


# Basic commands
@bot.message_handler(commands=["start"])
def start_command(message):
    """Handle /start command"""
    user_id = message.from_user.id
    username = message.from_user.username or "Unknown"
    
    # Register user if not exists
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
            conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error in start: {e}")
    
    # Escape owner username for Markdown
    escaped_owner = OWNER_USERNAME.replace("_", "\\_")
    
    welcome_msg = f"""
```
╔════════════════════════════════════════╗
║     🔥 INFERNO BOT - HIDAYA GATEWAY 🔥 ║
║                                        ║
║  Welcome to the Card Checker Bot!      ║
╚════════════════════════════════════════╝
```

*Available Commands:*
• `/hidaya <cc|mm|yy|cvv>` - Check card via Hidaya Gateway
• `/mass` - Mass check cards via .txt file
• `/register` - Register yourself
• `/plan` - View your current plan
• `/help` - Show help message

*Format:* `cc|mm|yy|cvv`
Example: `/hidaya 4532123456789012|12|25|123`

*Owner:* {escaped_owner}
"""
    try:
        bot.reply_to(message, welcome_msg, parse_mode="Markdown")
    except Exception as e:
        print(f"Error sending Markdown message: {e}")
        bot.reply_to(message, welcome_msg.replace("`", "").replace("*", ""))


@bot.message_handler(commands=["register"])
def register_command(message):
    """Handle /register command"""
    user_id = message.from_user.id
    username = message.from_user.username or "Unknown"
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
        
        if cursor.fetchone():
            conn.close()
            bot.reply_to(message, "```\n ✅ You are already registered!\n```", parse_mode="Markdown")
        else:
            cursor.execute("INSERT INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
            conn.commit()
            conn.close()
            bot.reply_to(message, "```\n ✅ Registration successful!\n``` You can now use the bot commands.", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Database Error: {e}")


@bot.message_handler(commands=["plan"])
def plan_command(message):
    """Handle /plan command"""
    user_id = message.from_user.id
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT plan FROM users WHERE user_id=?", (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            plan = user['plan']
            plan_info = {
                "basic": "Basic - Limited access, 60s cooldown",
                "premium": "Premium - Full access, 0s cooldown",
                "v1": "V1 Plan - Full access, 0s cooldown",
                "v2": "V2 Plan - Full access, 0s cooldown",
                "v3": "V3 Plan - Full access, 0s cooldown",
                "custom": "Custom Plan - Full access, 0s cooldown",
                "lifetime": "Lifetime - Full access, 0s cooldown"
            }
            bot.reply_to(message, f"```\n📋 Your Plan: {plan_info.get(plan, 'Unknown')}\n```", parse_mode="Markdown")
        else:
            bot.reply_to(message, "```\n ❌ You are not registered!\n``` Use `/register` first.", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Database Error: {e}")


@bot.message_handler(commands=["help"])
def help_command(message):
    """Handle /help command"""
    escaped_owner = OWNER_USERNAME.replace("_", "\\_")
    
    help_msg = f"""
```
╔════════════════════════════════════════╗
║            📖 HELP GUIDE               ║
╚════════════════════════════════════════╝
```

*Command Usage:*

1. *Card Check Command:*
   `/hidaya <cc|mm|yy|cvv>`
   
2. *Mass Check Command:*
   `/mass` (Then upload a .txt file)

3. *Admin Commands (Owner Only):*
   • `/admin` - Open Admin Control Panel

*Support:* {escaped_owner}
"""
    try:
        bot.reply_to(message, help_msg, parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, help_msg.replace("`", "").replace("*", ""))


# --- MASS CHECK FEATURE ---

@bot.message_handler(commands=["mass"])
def mass_check_start(message):
    """Start mass check process"""
    bot.reply_to(message, "Please upload a `.txt` file containing cards in `cc|mm|yy|cvv` format (one per line).")

@bot.message_handler(content_types=['document'])
def handle_document(message):
    """Handle uploaded document for mass check"""
    if not message.document.file_name.endswith('.txt'):
        return bot.reply_to(message, "❌ Please upload a `.txt` file.")
    
    user_id = message.from_user.id
    
    # Check registration
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT plan FROM users WHERE user_id=?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        return bot.reply_to(message, "❌ You must be registered to use mass check. Use `/register`.")
    
    # Download file
    file_info = bot.get_file(message.document.file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    
    try:
        cards = downloaded_file.decode('utf-8').splitlines()
    except UnicodeDecodeError:
        return bot.reply_to(message, "❌ Invalid file encoding. Please upload a standard text file.")

    valid_cards = []
    for card in cards:
        card = card.strip()
        if re.match(r'^\d{15,16}\|\d{2}\|\d{2,4}\|\d{3,4}$', card):
            valid_cards.append(card)
    
    if not valid_cards:
        return bot.reply_to(message, "❌ No valid cards found in the file. Format: `cc|mm|yy|cvv`")
    
    # Limit mass check
    plan = user['plan'].lower()
    # Premium users can check 10k, Basic users 10
    limit = 10000 if plan in ["premium", "v1", "v2", "v3", "custom", "lifetime"] else 10
    
    if len(valid_cards) > limit:
        bot.reply_to(message, f"⚠️ Your plan allows checking up to {limit} cards at once. I will process the first {limit} cards.")
        valid_cards = valid_cards[:limit]
    
    status_msg = bot.reply_to(message, f"🔄 Processing {len(valid_cards)} cards... 0/{len(valid_cards)}")
    
    results = []
    approved_count = 0
    declined_count = 0
    error_count = 0
    
    for i, card in enumerate(valid_cards):
        try:
            result = process_hidaya_card(card)
            status = result['status']
            results.append(f"{card} » {status}")
            
            if "Approved" in status:
                approved_count += 1
            elif "Declined" in status:
                declined_count += 1
            else:
                error_count += 1
            
            # Update status every 10 cards for small batches, every 50 for large
            update_interval = 10 if len(valid_cards) < 100 else 50
            if (i + 1) % update_interval == 0 or (i + 1) == len(valid_cards):
                try:
                    bot.edit_message_text(f"🔄 Processing {len(valid_cards)} cards...\n✅ Approved: {approved_count}\n❌ Declined: {declined_count}\n⚠️ Other: {error_count}\nProgress: {i+1}/{len(valid_cards)}", 
                                         status_msg.chat.id, status_msg.message_id)
                except:
                    pass
        except Exception as e:
            results.append(f"{card} » ❌ Error: {str(e)}")
            error_count += 1
            
    # Prepare Final Report
    report_header = f"📊 **MASS CHECK REPORT**\n\nTotal: {len(valid_cards)}\n✅ Approved: {approved_count}\n❌ Declined: {declined_count}\n⚠️ Other: {error_count}\n\n"
    
    if len(valid_cards) <= 20:
        # For small batches, send as text
        final_report = report_header + "\n".join([f"`{r}`" for r in results])
        bot.send_message(message.chat.id, final_report, parse_mode="Markdown")
    else:
        # For large batches, send as a file
        report_buffer = io.BytesIO()
        report_buffer.write("\n".join(results).encode('utf-8'))
        report_buffer.seek(0)
        bot.send_document(message.chat.id, report_buffer, visible_file_name="mass_check_report.txt", caption=report_header, parse_mode="Markdown")


# --- ADMIN PANEL ---

@bot.message_handler(commands=["admin"])
def admin_panel(message):
    """Admin control panel"""
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "❌ Access Denied: Owner Only.")
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_stats = types.InlineKeyboardButton("📊 Stats", callback_data="admin_stats")
    btn_users = types.InlineKeyboardButton("👥 Users", callback_data="admin_users")
    btn_premium = types.InlineKeyboardButton("💎 Add Premium", callback_data="admin_add_premium")
    btn_broadcast = types.InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")
    
    markup.add(btn_stats, btn_users, btn_premium, btn_broadcast)
    
    bot.reply_to(message, "🛠 **ADMIN CONTROL PANEL**\nSelect an option below:", reply_markup=markup, parse_mode="Markdown")


@bot.callback_query_handler(func=lambda call: call.data.startswith("admin_"))
def admin_callbacks(call):
    """Handle admin panel callbacks"""
    if call.from_user.id != ADMIN_ID:
        return bot.answer_callback_query(call.id, "❌ Access Denied.")
    
    if call.data == "admin_stats":
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM command_logs")
            total_checks = cursor.fetchone()[0]
            conn.close()
            
            stats_msg = f"📊 **BOT STATISTICS**\n\n👥 Total Users: {total_users}\n💳 Total Checks: {total_checks}"
            bot.edit_message_text(stats_msg, call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        except Exception as e:
            bot.answer_callback_query(call.id, f"Error: {e}")

    elif call.data == "admin_users":
        bot.answer_callback_query(call.id, "Feature coming soon!")
        
    elif call.data == "admin_add_premium":
        msg = bot.send_message(call.message.chat.id, "Please send the User ID to make Premium:")
        bot.register_next_step_handler(msg, process_add_premium)

    elif call.data == "admin_broadcast":
        msg = bot.send_message(call.message.chat.id, "Please send the message you want to broadcast:")
        bot.register_next_step_handler(msg, process_broadcast)


def process_add_premium(message):
    """Process adding premium user"""
    try:
        user_id = int(message.text)
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET plan='premium' WHERE user_id=?", (user_id,))
        if cursor.rowcount > 0:
            conn.commit()
            bot.reply_to(message, f"✅ User `{user_id}` is now a Premium member!", parse_mode="Markdown")
        else:
            bot.reply_to(message, f"❌ User `{user_id}` not found in database.")
        conn.close()
    except ValueError:
        bot.reply_to(message, "❌ Invalid User ID. Please send a number.")
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {e}")


def process_broadcast(message):
    """Process broadcast message"""
    msg_text = message.text
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users")
        users = cursor.fetchall()
        conn.close()
        
        success_count = 0
        for user in users:
            try:
                bot.send_message(user['user_id'], f"📢 **BROADCAST MESSAGE**\n\n{msg_text}", parse_mode="Markdown")
                success_count += 1
            except:
                continue
        bot.reply_to(message, f"✅ Broadcast sent to {success_count} users.")
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {e}")


# --- LEGACY ADMIN COMMANDS ---

@bot.message_handler(commands=["add_premium"])
def add_premium_command(message):
    """Admin command to give premium access"""
    if message.from_user.id != ADMIN_ID:
        return bot.reply_to(message, "❌ Access Denied: Owner Only.")
    
    try:
        args = message.text.split()
        if len(args) < 2:
            return bot.reply_to(message, "Usage: `/add_premium <user_id>`")
        
        user_id = int(args[1])
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET plan='premium' WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()
        bot.reply_to(message, f"✅ User `{user_id}` is now a Premium member!", parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(message, f"❌ Error: {str(e)}")


@bot.message_handler(func=lambda message: True)
def default_handler(message):
    """Handle any other message"""
    bot.reply_to(message, "```\n ❓ Unknown command!\n``` Use `/help` for available commands.", parse_mode="Markdown")


def main():
    """Main bot function"""
    print("Initializing database...")
    init_database()
    
    print("Starting Inferno Bot - Hidaya Gateway Version...")
    print(f"Admin ID: {ADMIN_ID}")
    print(f"Owner: {OWNER_USERNAME}")
    print("Bot is running. Press Ctrl+C to stop.")
    
    # Delete webhook to prevent 409 Conflict error
    try:
        print("Deleting existing webhook...")
        bot.remove_webhook()
        time.sleep(1)
    except Exception as e:
        print(f"Error deleting webhook: {e}")
    
    while True:
        try:
            print("Bot polling started...")
            bot.infinity_polling(timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"Polling error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()
