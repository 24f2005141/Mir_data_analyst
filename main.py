import logging
import os
import sys
import threading
import time

from dotenv import load_dotenv

from bot.log_server import start_server
from bot.telegram_bot import run_telegram_bot

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


def main():
    port = int(os.getenv("PORT", 8000))
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")

    logger.info("==============================================")
    logger.info("Starting Data Analyst Telegram Bot Application")
    logger.info(f"Log Server Port: {port}")
    logger.info(f"Public Log Base URL: {os.getenv('PUBLIC_BASE_URL', 'http://localhost:8000')}")
    logger.info("==============================================")

    # Start FastAPI log server in a background thread
    server_thread = threading.Thread(
        target=start_server,
        kwargs={"host": "0.0.0.0", "port": port},
        daemon=True,
    )
    server_thread.start()
    logger.info("Log HTTP server started successfully.")

    if not bot_token:
        logger.warning(
            "TELEGRAM_BOT_TOKEN is not set in environment or .env file.\n"
            "Log server is running. Please add TELEGRAM_BOT_TOKEN to .env to connect Telegram."
        )
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Exiting application.")
            sys.exit(0)
    else:
        run_telegram_bot(bot_token)


if __name__ == "__main__":
    main()
