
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


VIDEO_LIBRARY = {
    "indian": [
        "BAACAgUAAxkBAAMFayAsDQvVJ9Ua2dQD6Bnc2xkQUfkAAk4kAAIKfwhV89gMP8jDHp09BA",
        "BAACAgUAAxkBAAMHayAt0-mr_TCdKbdz0zphsMiejH0AAk8kAAIKfwhVQaseoWGeHOk9BA",
        "BAACAgUAAxkBAAMJayAuAgJdQLfZo-reEJ5gvN47GR8AAlEkAAIKfwhVHWR3bIB-MdQ9BA",
        "BAACAgUAAxkBAAMLayAuDn_XIX-szeiMe0ab_5UE7hkAAlIkAAIKfwhVtvhS09XdyPQ9BA",
        "BAACAgUAAxkBAAMNayAvWwSEZSWUBwdZUKpcTd8NNwUAAlQkAAIKfwhVUFk8ciLqFLk9BA",
        "BAACAgUAAxkBAAMlayA0saNnCu4bokATxffI5d7hgQwAAqIkAAIKfwhVllR4YHQdDqY9BA",
        "BAACAgUAAxkBAAMnayA08f-pzwaQqRmHDmSlKVFQJ0UAAr0jAAL9pQABVUPEckRj5OhOPQQ",
        "BAACAgUAAxkBAAMpayA1gBsOHiVnd9IXyrVUs9C1EKAAAqMkAAIKfwhVKsM7yaSKR0c9BA",
        "BAACAgUAAxkBAAMrayA1jhCGVN7czvvzt-koLOtj1vcAAqQkAAIKfwhVzO6yUNsClqY9BA",
        "BAACAgUAAxkBAAMtayA2WQasSjTuaJVSObrp7tXA1KUAAqUkAAIKfwhVNwsXw13S9IM9BA",
        "BAACAgUAAxkBAAMvayA2YBO0kB3K8b0tFnXNDMv4k7UAAqYkAAIKfwhVZJk-eu3uUyo9BA",
        "BAACAgUAAxkBAAMxayA2aQfqSdXuHSbjYdCD-2WcA_cAAqckAAIKfwhVmycwSTbpNGY9BA",
        "BAACAgUAAxkBAAMzayA2dfGuVkZgIoHcrAm6OUnJo4wAAqgkAAIKfwhVi7z3nQSILMY9BA",
        "BAACAgUAAxkBAAM1ayA2fnSCYOhtvihT8OC507x09CYAAqkkAAIKfwhVJnrVad7vFho9BA",
    ],

    "american": [
        "BAACAgUAAxkBAAMVayAv-0mmRW7OSXL2hqt3P1zg8c0AAlgkAAIKfwhVjBSJAknZjXE9BA",
        "BAACAgUAAxkBAAMTayAv5n4jCVKQqc-l0H8d3M_4uEkAAlckAAIKfwhVDr44sAN4Qh49BA",
        "BAACAgUAAxkBAAMXayAwFQ5u64la0kx65YBZ6PEp4pwAAlkkAAIKfwhVktHdPc3Unxg9BA",
        "BAACAgUAAxkBAAMRayAv30_Iu-EF7NyyST0AAVr43767AAJWJAACCn8IVfZF7RlVRgFOPQQ",
        "BAACAgUAAxkBAAMPayAvjaiE50AqermmR8cCbeSD28wAAlUkAAIKfwhVRpIkXeelcS89BA",
        "BAACAgUAAxkBAAMZayAwPvcf7IdOQw9dKbnGDeaFc9YAAlokAAIKfwhVfDyyqK2LMC09BA",
        "BAACAgUAAxkBAAM3ayA3gnJozqbz3SvVu9l_8dRpspIAAqskAAIKfwhV1pNaVIvhicE9BA",
        "BAACAgUAAxkBAAM5ayA32hJgnXhZ-pfQJVWkhA0fpwEAAqwkAAIKfwhVRKbSTIeRI1A9BA",
        "BAACAgUAAxkBAAM7ayA43BAqjOWAys4UucCsv7MJY2cAAq0kAAIKfwhVkKH2xt7DScM9BA",
        "BAACAgUAAxkBAAM9ayA4-AGaxO7W8Q8g7Q3kCLozoisAAt8lAAIQowABVbj3_6Q1nWWyPQQ",
        "BAACAgUAAxkBAAM_ayA5CumtYY45rbX8VzSYECgMW0sAAuElAAIQowABVToClJNvU7XxPQQ",
        "BAACAgUAAxkBAANBayA5DldGR0rMeX2YdDBieDoX0vQAAuIlAAIQowABVaO19q5jVPE6PQQ",
        "BAACAgUAAxkBAANDayA5MOhdv1hUR7wlV8O9wBWcVzkAAq4kAAIKfwhVDs56pHsCNqc9BA",
        "BAACAgUAAxkBAANFayA5TQABWFqOUFzBlp8W81SV4K3ZAAKvJAACCn8IVW-arBJ2xoSAPQQ",
        "BAACAgUAAxkBAANHayA5U5yYD9Y-1RNxXo_tBP2uIvUAAuAlAAIQowABVeqsUtVjJ1TwPQQ",
        "BAACAgUAAxkBAANJayA5VsgAATVJl4ZWMOujlW2KTAVQAALkJQACEKMAAVX1k0Jda-GbvT0E",
        "BAACAgUAAxkBAANLayA5g4B-SGTpJh4e21P4V55o4hsAAuMlAAIQowABVSDf0Z_84ECaPQQ",
    ],

    "japanese": [
        "BAACAgUAAxkBAAMbayAyFj61XYTPlBcy_n61AAE1Oft1AAKdJAACCn8IVaYsOTv8Jz-8PQQ",
        "BAACAgUAAxkBAAMdayAyU_1ViRc3AAFEkMRwMq7i4kixAAKeJAACCn8IVbozF_rGDMhiPQQ",
        "BAACAgUAAxkBAAMfayAyxRWHh-Yom2YS00dO6Tuf1UcAAp8kAAIKfwhV7pmIYRx-zWY9BA",
        "BAACAgUAAxkBAAMjayAzZAABTRu8unhfU2x6um7EqwABBQACoSQAAgp_CFUqOjILjBTPKT0E",
        "BAACAgUAAxkBAAMhayAy0lUOv-PAejmE9Rf5wG-WD4wAAqAkAAIKfwhVapc56AABn_9tPQQ",
    ],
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
        [InlineKeyboardButton("🎬 Sample Videos", callback_data=f"videos_{channel}")],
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
        "Choose a collection below to explore sample videos "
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

    elif data.startswith("videos_"):
        channel = data.replace("videos_", "")

        if channel not in CHANNELS:
            return

        videos = VIDEO_LIBRARY[channel]

        if not videos:
            await query.edit_message_text(
                "🎬 Sample videos will be added soon.\n\n"
                "Please check again later.",
                reply_markup=channel_menu(channel),
            )
            return

        await query.edit_message_text(
            f"🎬 Sending {CHANNELS[channel]['name']} sample videos..."
        )

        for file_id in videos:
            await context.bot.send_video(
                chat_id=query.message.chat_id,
                video=file_id,
            )

        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text="All sample videos have been sent.\n\nChoose another option:",
            reply_markup=channel_menu(channel),
        )


async def get_video_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not user or not user.username or not ADMIN_USERNAME:
        return

    if user.username.lower() != ADMIN_USERNAME.lower():
        return

    if not update.message or not update.message.video:
        return

    video = update.message.video

    await update.message.reply_text(
        "✅ Video received!\n\n"
        "Your video file ID:\n\n"
        f"{video.file_id}"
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


if __name__ == "__main__":
    main()
