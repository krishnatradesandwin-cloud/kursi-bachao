import asyncio
import hmac
import logging
import os

from aiohttp import web
from telegram import Update
from telegram.ext import Application, ContextTypes, TypeHandler

BOT_TOKEN = os.environ["BOT_TOKEN"]
TARGET_KEYWORD = os.getenv("TARGET_KEYWORD", "@ReportProtectionBot").casefold()
PORT = int(os.getenv("PORT", "10000"))
HOSTNAME = os.environ["RENDER_EXTERNAL_HOSTNAME"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
)
logger = logging.getLogger("channel-cleaner")

telegram_app = Application.builder().token(BOT_TOKEN).build()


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


async def health(request: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})


async def telegram_webhook(request: web.Request) -> web.Response:
    supplied_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token", ""
    )
    if not hmac.compare_digest(supplied_secret, WEBHOOK_SECRET):
        return web.Response(status=403, text="Forbidden")

    try:
        data = await request.json()
        update = Update.de_json(data, telegram_app.bot)
        await telegram_app.process_update(update)
        return web.Response(text="OK")
    except Exception:
        logger.exception("Failed to process Telegram webhook update")
        return web.Response(status=500, text="Internal Server Error")


async def start_app(app: web.Application) -> None:
    await telegram_app.initialize()
    telegram_app.add_handler(TypeHandler(Update, handle_update))
    await telegram_app.start()

    webhook_url = f"https://{HOSTNAME}/telegram"
    await telegram_app.bot.set_webhook(
        url=webhook_url,
        secret_token=WEBHOOK_SECRET,
        allowed_updates=["channel_post"],
        drop_pending_updates=True,
    )
    logger.info("Telegram webhook configured: %s", webhook_url)


async def stop_app(app: web.Application) -> None:
    try:
        await telegram_app.bot.delete_webhook()
    except Exception:
        logger.exception("Could not delete Telegram webhook during shutdown")

    if telegram_app.running:
        await telegram_app.stop()
    await telegram_app.shutdown()


def create_web_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_post("/telegram", telegram_webhook)
    app.on_startup.append(start_app)
    app.on_cleanup.append(stop_app)
    return app


if __name__ == "__main__":
    web.run_app(create_web_app(), host="0.0.0.0", port=PORT)
