import json
import os
from datetime import datetime

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")


def bn(number):
    """Convert English numbers to Bengali."""
    return str(number).translate(
        str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    )


def get_time(value):
    if not value:
        return "উল্লেখ নেই"

    try:
        dt = datetime.fromisoformat(value)
        return dt.strftime("%d-%m-%Y %H:%M")
    except:
        return str(value)


def process_json(raw):

    data = json.loads(raw)

    details = data.get("details", [])

    if isinstance(details, str):
        details = json.loads(details)

    if not details:
        return "কোনো বেটের তথ্য পাওয়া যায়নি।"

    bet = details[0]

    bet_id = bet.get("betId", "N/A")
    match = bet.get("eventName", "N/A")
    competition = bet.get("competitionName", "N/A")
    selection = bet.get("selectionName", "N/A")
    match_type = bet.get("matchType", "N/A")

    amount = bet.get("betAmount", "N/A")
    odds = bet.get("totalOddsMatched")

    if odds is None:
        odds = bet.get("oddsReq", "N/A")

    pay = bet.get("payAmount", "N/A")
    runs_req = bet.get("runsReq", "N/A")
    runs_matched = bet.get("runsMatched", "N/A")

    match_amount = bet.get("matchAmount", "N/A")
    unmatched = bet.get("unMatchAmount", "N/A")

    bet_time = get_time(bet.get("betTime"))
    exposure = data.get("totalExposure", "N/A")

    message = f"""
প্রিয় গ্রাহক,

আপনার বেট (আইডি: {bet_id}, {match} — {selection}, {match_type}) সংক্রান্ত তথ্য যাচাই করা হয়েছে।

🏏 ম্যাচের বিবরণ:

টুর্নামেন্ট: {competition}
ম্যাচ: {match}
সিলেকশন: {selection}

💰 বেটের বিবরণ:

বেট অ্যামাউন্ট: {amount}
ম্যাচড অডস: {odds}
Pay Amount: {pay}
Matched Amount: {match_amount}
Unmatched Amount: {unmatched}

📊 অতিরিক্ত তথ্য:

Runs Required: {runs_req}
Runs Matched: {runs_matched}
Total Exposure: {exposure}

⏰ বেটের সময়:
{bet_time}

উপরের তথ্য প্রদত্ত সিস্টেম ডেটা অনুযায়ী সাজানো হয়েছে। চূড়ান্ত Settlement বা Win/Loss নিশ্চিত করতে সংশ্লিষ্ট Settlement Data যাচাই করা প্রয়োজন।

ধন্যবাদ।
"""

    return message


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "স্বাগতম!\n\nJSON Data পাঠান। আমি সেটি বাংলায় সাজিয়ে দেব।"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    raw = update.message.text

    try:
        result = process_json(raw)

        await update.message.reply_text(result)

    except Exception as e:

        await update.message.reply_text(
            "❌ JSON পড়তে সমস্যা হয়েছে।\n"
            "সঠিক JSON Format পাঠান।"
        )


def main():

    if not TOKEN:
        raise ValueError("BOT_TOKEN সেট করা হয়নি!")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("Telegram Bot Started!")

    app.run_polling()


if __name__ == "__main__":
    main()
