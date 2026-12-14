
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip().lstrip("@")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
RENDER_HOSTNAME = os.getenv("RENDER_EXTERNAL_HOSTNAME")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

if not WEBHOOK_SECRET:
    raise RuntimeError("WEBHOOK_SECRET is missing")

if not RENDER_HOSTNAME:
    raise RuntimeError("RENDER_EXTERNAL_HOSTNAME is missing")


CHANNELS = {
    "indian": {
        "name": "🇮🇳 Indian Video Collection",
        "price": 100,
    },
    "american": {
        "name": "🇺🇸 American Video Collection",
        "price": 150,
    },
    "japanese": {
        "name": "🇯🇵 Japanese Video Collection",
        "price": 150,
    },
}

# Add your Telegram video file IDs here later.
VIDEO_LIBRARY = {
    "indian": {"preview": [], "full": []},
    "american": {"preview": [], "full": []},
    "japanese": {"preview": [], "full": []},
}


def main_menu():
    keyboard = [
        [InlineKeyboardButton("🇮🇳 Indian Collection", callback_data="channel_indian")],
        [InlineKeyboardButton("🇺🇸 American Collection", callback_data="channel_american")],
        [InlineKeyboardButton("🇯🇵 Japanese Collection", callback_data="channel_japanese")],
        [InlineKeyboardButton("💳 Membership & Pricing", callback_data="all_prices")],
        [InlineKeyboardButton("📩 Contact Admin", callback_data="contact")],
    ]
    return InlineKeyboardMarkup(keyboard)


def channel_menu(channel):
    keyboard = [
        [InlineKeyboardButton("▶️ Short Preview Videos", callback_data=f"videos_{channel}_preview")],
        [InlineKeyboardButton("🎬 Full Sample Videos", callback_data=f"videos_{channel}_full")],
        [InlineKeyboardButton("💳 Membership & Pricing", callback_data=f"price_{channel}")],
        [InlineKeyboardButton("⬅️ Back to Main Menu", callback_data="home")],
    ]
    return InlineKeyboardMarkup(keyboard)


def contact_keyboard():
    keyboard = []
    if ADMIN_USERNAME:
        keyboard.append([
            InlineKeyboardButton(
                "📩 Contact Admin",
                url=f"https://t.me/{ADMIN_USERNAME}"
            )
        ])
    keyboard.append([
        InlineKeyboardButton("⬅️ Main Menu", callback_data="home")
    ])
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to Premium Video Vault!\n\n"
        "Choose a collection below to explore previews, sample videos "
        "and membership prices.",
        reply_markup=main_menu(),
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "home":
        await query.edit_message_text(
            "🏠 Premium Video Vault\n\nChoose a collection:",
            reply_markup=main_menu(),
        )

    elif data.startswith("channel_"):
        channel = data.replace("channel_", "")
        if channel not in CHANNELS:
            return

        await query.edit_message_text(
            f"{CHANNELS[channel]['name']}\n\nChoose an option:",
            reply_markup=channel_menu(channel),
        )

    elif data == "all_prices":
        message = "💳 MEMBERSHIP & PRICING\n\n"
        for channel in CHANNELS.values():
            message += f"{channel['name']} — ₹{channel['price']}\n"

        message += (
            "\nEach collection has a separate membership.\n"
            "Contact the admin to purchase."
        )
        await query.edit_message_text(
            message,
            reply_markup=contact_keyboard(),
        )

    elif data == "contact":
        await query.edit_message_text(
            "📩 Contact the admin for membership, payment instructions "
            "or other help.",
            reply_markup=contact_keyboard(),
        )

    elif data.startswith("price_"):
        channel = data.replace("price_", "")
        if channel not in CHANNELS:
            return

        item = CHANNELS[channel]
        await query.edit_message_text(
            f"{item['name']}\n\n"
            f"Membership price: ₹{item['price']}\n\n"
            "To purchase:\n"
            "1. Contact the admin.\n"
            "2. The admin will personally send you the UPI QR code.\n"
            "3. Send your payment proof to the admin.\n"
            "4. The admin will manually verify the payment and send "
            "the channel invite.\n\n"
            "Payment and membership are handled manually.",
            reply_markup=contact_keyboard(),
        )

    elif data.startswith("buy_"):
        channel = data.replace("buy_", "")
        if channel not in CHANNELS:
            return

        item = CHANNELS[channel]
        await query.edit_message_text(
            f"Selected: {item['name']}\n"
            f"Amount: ₹{item['price']}\n\n"
            "Contact the admin to receive the UPI QR code. "
            "After payment, send the payment proof to the admin. "
            "Membership access is provided manually after verification.",
            reply_markup=contact_keyboard(),
        )

    elif data.startswith("videos_"):
        parts = data.split("_")
        if len(parts) != 3:
            return

        channel, video_type = parts[1], parts[2]

        if channel not in CHANNELS or video_type not in ("preview", "full"):
            return

        videos = VIDEO_LIBRARY[channel][video_type]

        if not videos:
            await query.edit_message_text(
                "🎬 Sample videos will be added soon.\n\n"
                "Please check again later.",
                reply_markup=channel_menu(channel),
            )
            return

        await query.edit_message_text(
            f"Sending {CHANNELS[channel]['name']} videos..."
        )

        for file_id in videos:
            await context.bot.send_video(
                chat_id=query.message.chat_id,
                video=file_id,
            )

        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text="Choose another option:",
            reply_markup=channel_menu(channel),
        )


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.VIDEO, get_video_id))

    app.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        url_path="telegram",
        webhook_url=f"https://{RENDER_HOSTNAME}/telegram",
        secret_token=WEBHOOK_SECRET,
        drop_pending_updates=True,
    )


async def get_video_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not user or user.username != ADMIN_USERNAME:
        return

    video = update.message.video

    if video:
        await update.message.reply_text(
            "Your video file ID:\n\n"
            f"`{video.file_id}`",
            parse_mode="Markdown",
        )

if __name__ == "__main__":
    main()
