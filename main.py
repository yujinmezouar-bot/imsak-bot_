import requests
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# 🔴 PUT YOUR NEW TOKEN HERE
BOT_TOKEN = "8516201074:AAFpjHk87FfBoJprLYcKj9mtF6JN9SJ8GSA"

# Store user cities in memory
user_cities = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📍 Please enter your city in Algeria.\n\nExample: Kolea, Tipaza, Alger, Oran..."
    )


async def handle_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    user_cities[update.effective_user.id] = city

    await update.message.reply_text(
        f"✅ City saved: {city}\n\nFetching prayer times..."
    )

    await send_three_days(update, context, city)


async def send_three_days(update: Update, context: ContextTypes.DEFAULT_TYPE, city):
    try:
        message = "🕌 Imsak & Fajr Times\n\n"

        for i in range(3):
            day = datetime.now() + timedelta(days=i)
            date_str = day.strftime("%d-%m-%Y")

            url = (
                f"https://api.aladhan.com/v1/timingsByCity/{date_str}"
                f"?city={city}&country=Algeria&method=3&timezone=Africa/Algiers"
            )

            response = requests.get(url)
            data = response.json()

            if data["code"] != 200:
                await update.message.reply_text("⚠️ City not found. Please try again.")
                return

            imsak = data["data"]["timings"]["Imsak"]
            fajr = data["data"]["timings"]["Fajr"]

            label = ["Today", "Tomorrow", "After Tomorrow"][i]

            message += (
                f"📅 {label}\n"
                f"Imsak: {imsak}\n"
                f"Fajr: {fajr}\n\n"
            )

        await update.message.reply_text(message)

    except Exception:
        await update.message.reply_text("⚠️ Error retrieving prayer times.")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_city))

    print("✅ Bot is running...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
