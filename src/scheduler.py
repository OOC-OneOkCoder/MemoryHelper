import os
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram.ext import Application
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from src import db

ALLOWED_USER_ID = int(os.environ.get("ALLOWED_USER_ID", "0"))

async def send_due_reviews(app: Application):
    """Fetch due memories and send them to the user."""
    memories = await db.get_due_memories()
    if not memories:
        logging.info("No memories due for review.")
        return

    logging.info(f"Sending {len(memories)} reviews.")

    for memory in memories:
        keyboard = [
            [
                InlineKeyboardButton("🟢 Easy", callback_data=f"review_5_{memory['id']}"),
                InlineKeyboardButton("🟡 Hard", callback_data=f"review_3_{memory['id']}"),
                InlineKeyboardButton("🔴 Forgot", callback_data=f"review_1_{memory['id']}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        try:
            if memory["media_type"] == "photo":
                await app.bot.send_photo(
                    chat_id=ALLOWED_USER_ID,
                    photo=memory["file_id"],
                    caption=memory["content"],
                    reply_markup=reply_markup
                )
            elif memory["media_type"] == "voice":
                await app.bot.send_voice(
                    chat_id=ALLOWED_USER_ID,
                    voice=memory["file_id"],
                    caption=memory["content"],
                    reply_markup=reply_markup
                )
            else:
                await app.bot.send_message(
                    chat_id=ALLOWED_USER_ID,
                    text=memory["content"],
                    reply_markup=reply_markup
                )
        except Exception as e:
            logging.error(f"Failed to send review for memory {memory['id']}: {e}")

def setup_scheduler(app: Application) -> AsyncIOScheduler:
    """Initialize and start the background scheduler."""
    scheduler = AsyncIOScheduler()
    
    # Run the check every hour
    scheduler.add_job(
        send_due_reviews, 
        'interval', 
        hours=1, 
        kwargs={'app': app}, 
        id="review_job", 
        replace_existing=True
    )
    
    scheduler.start()
    return scheduler
