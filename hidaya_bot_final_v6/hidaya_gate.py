"""
Hidaya Gateway Telegram Bot Handler
Handles /hidaya command for card checking via hidaya.org
"""

import time
import sqlite3
from hidaya_fast_module import process_hidaya_fast as process_hidaya_card


def register_hidaya_handler(bot, get_cursor, is_group_approved):
    """
    Register the Hidaya gateway command handler
    """
    
    # Store last command usage times
    user_cooldowns = {}
    
    @bot.message_handler(commands=["hidaya"])
    def hidaya_command(message):
        try:
            user_id = message.from_user.id
            
            # Cooldown check
            current_time = time.time()
            
            # 1. Registration Check & Plan Retrieval
            # Using a direct connection here for robustness
            from main import get_db_connection
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT plan FROM users WHERE user_id=?", (user_id,))
            user = cursor.fetchone()
            conn.close()

            if not user:
                bot.reply_to(message, "```\n ❌ You are not registered!\n``` Use `/register` first.", parse_mode="Markdown")
                return

            plan = user['plan'].lower()
            
            # Cooldown Logic
            if user_id in user_cooldowns:
                time_passed = current_time - user_cooldowns[user_id]["last_used"]
                
                if plan in ["premium", "v1", "v2", "v3", "custom", "lifetime"]:
                    cooldown_duration = 10  # 10 seconds for premium
                else:
                    cooldown_duration = 60  # 60 seconds for basic
                
                if time_passed < cooldown_duration:
                    remaining = int(cooldown_duration - time_passed)
                    bot.reply_to(message, f"```\n ⏳ Cooldown: Please wait {remaining} seconds\n```", parse_mode="Markdown")
                    return

            # 2. Group Check - REMOVED AS REQUESTED
            # No longer checking for group membership

            # 3. Input Parsing
            parts = message.text.split()
            if len(parts) != 2:
                bot.reply_to(message, "```\n ⚠️ Usage: /hidaya <cc|mm|yy|cvv>\n```", parse_mode="Markdown")
                return

            cc_input = parts[1].replace(" ", "")
            split = cc_input.split("|")
            gate = "Hidaya Foundation Gateway"
            
            if len(split) != 4:
                bot.reply_to(message, "```\n ⚠️ Invalid format!\nUse: /hidaya <cc|mm|yy|cvv>\n```", parse_mode="Markdown")
                return

            # 4. Start Check
            loading_text = f"```\nProcessing Your Request. . .\n```• Card : `{cc_input}`\n• Gate : {gate}"
            try:
                loading_msg = bot.reply_to(message, loading_text, parse_mode="Markdown")
            except Exception as e:
                print(f"Error sending loading message: {e}")
                loading_msg = bot.reply_to(message, loading_text.replace("`", ""))
            
            chat_id, message_id = loading_msg.chat.id, loading_msg.message_id

            result = process_hidaya_card(cc_input)
            bin_data = result.get("bin", {})

            # 5. Update cooldown time
            user_cooldowns[user_id] = {
                "last_used": current_time,
                "plan": plan
            }

            # 6. Final Response
            final_msg = (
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
            try:
                bot.edit_message_text(final_msg, chat_id=chat_id, message_id=message_id, parse_mode="Markdown")
            except Exception as e:
                print(f"Error editing message with Markdown: {e}")
                bot.edit_message_text(final_msg.replace("`", "").replace("*", ""), chat_id=chat_id, message_id=message_id)

            # Log to DB
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO command_logs (user_id, command, card_bin, status) VALUES (?, ?, ?, ?)",
                    (user_id, "hidaya", cc_input[:6], result['status'])
                )
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Logging error: {e}")

        except Exception as e:
            try:
                bot.reply_to(message, f"⚠️ An error occurred: `{e}`", parse_mode="Markdown")
            except:
                bot.reply_to(message, f"⚠️ An error occurred: {e}")
