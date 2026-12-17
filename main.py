import logging
import os

from telegram import Update
from telegram.ext import Application, ContextTypes, TypeHandler

BOT_TOKEN = os.environ["BOT_TOKEN"]
TARGET_KEYWORD = os.getenv("TARGET_KEYWORD", "@ReportProtectionBot").casefold()
PORT = int(os.getenv("PORT", "10000"))
RENDER_EXTERNAL_HOSTNAME = os.environ["RENDER_EXTERNAL_HOSTNAME"]
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
logger = logging.getLogger("channel-cleaner")


async def handle_update(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.channel_post
    if message is None:
        return

    content = message.text or message.caption or ""
    if TARGET_KEYWORD not in content.casefold():
        return

    try:
        await message.delete()
        logger.info(
            "Deleted matching channel post: chat_id=%s message_id=%s",
            message.chat_id,
            message.message_id,
        )
    except Exception:
        logger.exception(
            "Could not delete matching post: chat_id=%s message_id=%s",
            message.chat_id,
            message.message_id,
        )


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(TypeHandler(Update, handle_update))

    webhook_url = f"https://{RENDER_EXTERNAL_HOSTNAME}/telegram"

    logger.info("Starting Telegram webhook on port %s", PORT)
    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path="telegram",
        webhook_url=webhook_url,
        secret_token=WEBHOOK_SECRET or None,
        allowed_updates=["channel_post"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
