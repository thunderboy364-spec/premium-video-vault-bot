
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# ==========================================
# PREMIUM VIDEO VAULT CONFIGURATION
# ==========================================

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "").strip().lstrip("@")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing!")

# ==========================================
# VIDEO COLLECTIONS AND PRICES
# ==========================================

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

# Add video file IDs here later
VIDEO_LIBRARY = {
    "indian": {
        "preview": [],
        "full": [],
    },
    "american": {
        "preview": [],
        "full": [],
    },
    "japanese": {
        "preview": [],
        "full": [],
    },
}

# ==========================================
# MAIN MENU
# ==========================================

def main_menu():

    buttons = [
        [InlineKeyboardButton(
            "🇮🇳 Indian Videos",
            callback_data="channel:indian"
        )],

        [InlineKeyboardButton(
            "🇺🇸 American Videos",
            callback_data="channel:american"
        )],

        [InlineKeyboardButton(
            "🇯🇵 Japanese Videos",
            callback_data="channel:japanese"
        )],

        [InlineKeyboardButton(
            "💎 Membership & Pricing",
            callback_data="membership"
        )],

        [InlineKeyboardButton(
            "📩 Contact Admin",
            callback_data="contact"
        )],
    ]

    return InlineKeyboardMarkup(buttons)


# ==========================================
# COLLECTION MENU
# ==========================================

def channel_menu(channel):

    buttons = [
        [InlineKeyboardButton(
            "🎬 Short Preview Videos",
            callback_data=f"videos:{channel}:preview"
        )],

        [InlineKeyboardButton(
            "🎥 Full Sample Videos",
            callback_data=f"videos:{channel}:full"
        )],

        [InlineKeyboardButton(
            "💎 Membership & Pricing",
            callback_data=f"price:{channel}"
        )],

        [InlineKeyboardButton(
            "⬅️ Main Menu",
            callback_data="home"
        )],
    ]

    return InlineKeyboardMarkup(buttons)


# ==========================================
# CONTACT ADMIN MENU
# ==========================================

def contact_keyboard():

    if ADMIN_USERNAME:

        return InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "📩 Contact Admin",
                url=f"https://t.me/{ADMIN_USERNAME}"
            )],

            [InlineKeyboardButton(
                "⬅️ Main Menu",
                callback_data="home"
            )],
        ])

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "⬅️ Main Menu",
            callback_data="home"
        )]
    ])


# ==========================================
# START COMMAND
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    welcome = (
        "👑 WELCOME TO PREMIUM VIDEO VAULT\n\n"

        "Explore our three video collections!\n\n"

        "🇮🇳 Indian Collection\n"
        "🇺🇸 American Collection\n"
        "🇯🇵 Japanese Collection\n\n"

        "🎬 Watch short preview videos\n"
        "🎥 Explore full sample videos\n"
        "💎 Check membership prices\n\n"

        "Choose your preferred collection below.\n\n"

        "🔞 18+ only."
    )

    await update.message.reply_text(
        welcome,
        reply_markup=main_menu()
    )


# ==========================================
# BUTTON HANDLER
# ==========================================

async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    data = query.data

    # MAIN MENU
    if data == "home":

        await query.edit_message_text(
            "👑 PREMIUM VIDEO VAULT\n\n"
            "Select your preferred collection:",
            reply_markup=main_menu()
        )

    # COLLECTION SELECTION
    elif data.startswith("channel:"):

        channel = data.split(":")[1]

        await query.edit_message_text(
            f"{CHANNELS[channel]['name']}\n\n"
            "Choose an option below:",
            reply_markup=channel_menu(channel)
        )

    # VIDEO COLLECTIONS
    elif data.startswith("videos:"):

        _, channel, video_type = data.split(":")

        videos = VIDEO_LIBRARY[channel][video_type]

        title = (
            "🎬 SHORT PREVIEW VIDEOS"
            if video_type == "preview"
            else "🎥 FULL SAMPLE VIDEOS"
        )

        if not videos:

            await query.edit_message_text(
                f"{CHANNELS[channel]['name']}\n\n"
                f"{title}\n\n"
                "📂 Sample videos will be added soon.",
                reply_markup=channel_menu(channel)
            )

        else:

            await query.edit_message_text(
                f"{CHANNELS[channel]['name']}\n\n{title}"
            )

            for file_id in videos:

                await query.message.reply_video(video=file_id)

            await query.message.reply_text(
                "Choose another option:",
                reply_markup=channel_menu(channel)
            )

    # MEMBERSHIP PRICES
    elif data == "membership":

        buttons = [
            [InlineKeyboardButton(
                "🇮🇳 Indian — ₹100",
                callback_data="price:indian"
            )],

            [InlineKeyboardButton(
                "🇺🇸 American — ₹150",
                callback_data="price:american"
            )],

            [InlineKeyboardButton(
                "🇯🇵 Japanese — ₹150",
                callback_data="price:japanese"
            )],

            [InlineKeyboardButton(
                "⬅️ Main Menu",
                callback_data="home"
            )],
        ]

        await query.edit_message_text(

            "🔥 VIDEO COLLECTION - PRICE LIST 🔥\n\n"

            "🇮🇳 Indian Video Collection\n"
            "💰 Price: ₹100\n\n"

            "🇺🇸 American Video Collection\n"
            "💰 Price: ₹150\n\n"

            "🇯🇵 Japanese Video Collection\n"
            "💰 Price: ₹150\n\n"

            "━━━━━━━━━━━━━━━━━━\n\n"

            "📦 Select your preferred membership.\n\n"

            "Each collection has a separate membership.",

            reply_markup=InlineKeyboardMarkup(buttons)
        )

    # INDIVIDUAL MEMBERSHIP
    elif data.startswith("price:"):

        channel = data.split(":")[1]

        name = CHANNELS[channel]["name"]
        price = CHANNELS[channel]["price"]

        await query.edit_message_text(

            "💎 MEMBERSHIP DETAILS\n\n"

            f"{name}\n"
            f"💰 Price: ₹{price}\n\n"

            "📦 HOW TO PLACE YOUR ORDER\n\n"

            "1️⃣ Select Buy Membership.\n\n"

            "2️⃣ Contact the admin directly.\n\n"

            "3️⃣ Receive the UPI QR code from the admin.\n\n"

            "4️⃣ Complete your payment.\n\n"

            "5️⃣ Send your payment screenshot to the admin.\n\n"

            "6️⃣ After payment verification, receive your "
            "channel invitation link.\n\n"

            "━━━━━━━━━━━━━━━━━━\n\n"

            "✅ Payment verification is handled manually.\n"
            "🔒 No automatic payment or subscription system.",

            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "🛒 Buy Membership",
                    callback_data=f"buy:{channel}"
                )],

                [InlineKeyboardButton(
                    "⬅️ Main Menu",
                    callback_data="home"
                )],
            ])
        )

    # BUY MEMBERSHIP
    elif data.startswith("buy:"):

        channel = data.split(":")[1]

        name = CHANNELS[channel]["name"]
        price = CHANNELS[channel]["price"]

        await query.edit_message_text(

            "🛒 YOUR ORDER DETAILS\n\n"

            f"Selected Collection: {name}\n"
            f"Amount: ₹{price}\n\n"

            "📩 Contact the admin to place your order.\n\n"

            "The admin will personally send you the UPI QR code.\n\n"

            "After completing payment, send your payment proof "
            "to the admin.\n\n"

            "Your channel invitation will be provided "
            "after successful payment verification.",

            reply_markup=contact_keyboard()
        )

    # CONTACT ADMIN
    elif data == "contact":

        await query.edit_message_text(

            "📩 CONTACT ADMIN\n\n"

            "For membership enquiries, UPI QR codes, "
            "payment and channel access, contact the admin directly.",

            reply_markup=contact_keyboard()
        )


# ==========================================
# RUN THE BOT
# ==========================================

def main():

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(CallbackQueryHandler(handle_buttons))

    print("Premium Video Vault is running!")

    app.run_polling()


if __name__ == "__main__":
    main()
