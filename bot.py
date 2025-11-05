import telebot
import threading
import time
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ✅ PASTE YOUR BOT TOKEN HERE
BOT_TOKEN = "7901997929:AAHmlgWrOMz_W-2zSG334MrtBPDKug1EqJE"

bot = telebot.TeleBot(BOT_TOKEN)

# ✅ CHANNEL LIST (3 forced join)
CHANNELS = [
    "@punchytosis",
    "@viernable",
    "@sieextern"
]

# ✅ Check membership for all channels
def is_member_all(user_id):
    for ch in CHANNELS:
        try:
            member = bot.get_chat_member(ch, user_id)
            if member.status not in ["member", "administrator", "creator"]:
                return False
        except:
            return False
    return True


# ✅ AUTO DELETE VIDEO AFTER 30 MINUTES
def delete_after_delay(chat_id, message_id, delay=1800):
    time.sleep(delay)
    try:
        bot.delete_message(chat_id, message_id)
    except:
        pass


def send_video_with_autodelete(chat_id, video_url, caption=None):
    msg = bot.send_video(chat_id, video_url, caption=caption)

    # Start delete timer
    threading.Thread(
        target=delete_after_delay,
        args=(chat_id, msg.message_id)
    ).start()


# ✅ START COMMAND
@bot.message_handler(commands=['start'])
def start(message):
    user = message.from_user
    name = user.first_name.upper()

    # ✅ If user has joined all channels
    if is_member_all(user.id):
        safety_text = (
            "⚠️ *Safety Notice*\n\n"
            "To keep this bot safe and reduce the chances of Telegram restrictions, "
            "all videos shared by the bot are *automatically deleted after 30 minutes*.\n\n"
            "✅ Enjoy safely!"
        )
        bot.send_message(message.chat.id, safety_text, parse_mode="Markdown")
        return

    # ✅ If user NOT joined → Show join buttons
    markup = InlineKeyboardMarkup(row_width=2)

    markup.add(
        InlineKeyboardButton("📡 Join Channel 1", url="https://t.me/punchytosis"),
        InlineKeyboardButton("📡 Join Channel 2", url="https://t.me/viernable"),
    )
    markup.add(
        InlineKeyboardButton("📡 Join Channel 3", url="https://t.me/sieextern")
    )
    markup.add(
        InlineKeyboardButton("🔄 Try Again", callback_data="retry")
    )

    bot.send_message(
        message.chat.id,
        f"👋 **HEY {name}**\n\n"
        f"✨ Please join *ALL* channels below to continue:",
        parse_mode="Markdown",
        reply_markup=markup
    )


# ✅ RETRY BUTTON HANDLER
@bot.callback_query_handler(func=lambda call: call.data == "retry")
def retry_check(call):
    if is_member_all(call.from_user.id):
        bot.answer_callback_query(call.id, "✅ Verified!")
        bot.send_message(call.message.chat.id, "✅ You joined all channels. You can use the bot now.")
    else:
        bot.answer_callback_query(call.id, "❌ Not yet joined!")
        bot.send_message(call.message.chat.id, "❌ You must join all channels first.")


# ✅ DEMO VIDEO TEST
@bot.message_handler(commands=['demo'])
def demo_video(message):
    send_video_with_autodelete(
        message.chat.id,
        "https://example.com/sample.mp4",
        caption="🎬 Your requested video!\n⏳ *This will auto-delete in 30 minutes*"
    )


# ✅ KEEP BOT RUNNING
bot.infinity_polling()
