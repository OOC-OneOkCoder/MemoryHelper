import os
import logging
from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from src.db import init_db
from src.handlers import start_command, handle_message, handle_callback_query
from src.scheduler import setup_scheduler

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def post_init(app: Application):
    """Run startup tasks before polling begins."""
    await init_db()
    logging.info("Database initialized.")
    
    # Store the scheduler in app.bot_data so we have a reference to it
    app.bot_data["scheduler"] = setup_scheduler(app)
    logging.info("Scheduler started.")

def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        logging.error("TELEGRAM_BOT_TOKEN is not set.")
        return

    allowed_user_id = os.environ.get("ALLOWED_USER_ID")
    if not allowed_user_id:
        logging.error("ALLOWED_USER_ID is not set.")
        return

    # Build Application
    app = Application.builder().token(token).post_init(post_init).build()

    # Add Handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(handle_callback_query))

    # Start Polling
    logging.info("Starting bot...")
    app.run_polling()

if __name__ == "__main__":
    main()
