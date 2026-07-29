import asyncio
import json
import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (ApplicationBuilder, CommandHandler, ContextTypes,
                          MessageHandler, filters)

from agent.core import DataAnalystAgent

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

agent = DataAnalystAgent()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles /start command."""
    if update.message:
        await update.message.reply_text("Data Analyst Agent Bot is ready.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles incoming plain-text data analysis questions."""
    if not update.message or not update.message.text:
        return

    chat_id = update.message.chat_id
    user_text = update.message.text.strip()
    session_id = f"chat_{chat_id}"

    public_base_url = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000").rstrip("/")
    log_url = f"{public_base_url}/run.jsonl"

    logger.info(f"Received message from chat {chat_id}: {user_text}")

    # Process message via DataAnalystAgent engine
    result_json = agent.process_message(
        user_message=user_text,
        session_id=session_id,
        log_url=log_url,
    )

    # Format reply as EXACTLY one JSON object string
    reply_str = json.dumps(result_json, ensure_ascii=False)
    logger.info(f"Replying to chat {chat_id}: {reply_str}")

    await update.message.reply_text(reply_str)


def run_telegram_bot(token: str):
    """Runs the Telegram bot using long polling."""
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Starting Telegram Bot listener...")
    app.run_polling()


if __name__ == "__main__":
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable is not set!")
    else:
        run_telegram_bot(bot_token)
