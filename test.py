import logging
from datetime import datetime, timedelta, timezone

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ---------------------- تنظیمات ----------------------
BOT_TOKEN = "8108974126:AAEcyWYvz_qfwF88tKSUWWm5ItK8hkE5wFw"
TARGET_USER_ID = 5789344371

PRIVATE_ONLY = True
COOLDOWN = timedelta(minutes=30)
ALLOW_ALL_TEMP = False
AUTO_REPLY_TEXT = "زانکو الان مشغول نوشتن ابزاره؛ لطفاً فعلاً پیام ندهید تا خودش بیاد."

# ---------------------- لاگینگ ----------------------
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("zanko-bot")

last_reply_at: dict[int, datetime] = {}


# ---------------------- هندلرها ----------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user:
        await update.message.reply_text("سلام! برای دیدن آیدی خودت /whoami را بفرست.")


async def whoami(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if user:
        await update.message.reply_text(f"User ID: {user.id}\nUsername: @{user.username}")


async def guard_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_user:
        return

    user = update.effective_user
    chat = update.effective_chat
    now = datetime.now(timezone.utc)

    if PRIVATE_ONLY and chat and chat.type != "private":
        return

    if ALLOW_ALL_TEMP:
        last = last_reply_at.get(user.id)
        if last is None or now - last >= COOLDOWN:
            await update.message.reply_text(AUTO_REPLY_TEXT)
            last_reply_at[user.id] = now
        return

    if user.id != TARGET_USER_ID:
        return

    last = last_reply_at.get(user.id)
    if last and now - last < COOLDOWN:
        return

    await update.message.reply_text(AUTO_REPLY_TEXT)
    last_reply_at[user.id] = now


# ---------------------- اجرای برنامه ----------------------
def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("توکن BOT_TOKEN تنظیم نشده است.")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("whoami", whoami))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, guard_handler))

    logger.info("Bot is running… Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
