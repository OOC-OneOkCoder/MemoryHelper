import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from src import db
from src.sm2 import calculate_sm2

ALLOWED_USER_ID = int(os.environ.get("ALLOWED_USER_ID", "0"))

async def is_allowed(update: Update) -> bool:
    user_id = update.effective_user.id
    if user_id != ALLOWED_USER_ID:
        logging.warning(f"Unauthorized access attempt from user {user_id}")
        return False
    return True

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_allowed(update):
        return
    await update.message.reply_text(
        "🧠 Welcome to MemoryHelper!\n\n"
        "Send me any text, photo, or voice note to memorize. "
        "I will schedule reviews for you automatically."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_allowed(update):
        return

    message = update.message
    
    media_type = "text"
    file_id = None
    content = None

    if message.photo:
        media_type = "photo"
        file_id = message.photo[-1].file_id  # Get the highest resolution photo
        content = message.caption
    elif message.voice:
        media_type = "voice"
        file_id = message.voice.file_id
        content = message.caption
    elif message.text:
        media_type = "text"
        content = message.text
    else:
        await message.reply_text("I can only memorize text, photos, and voice notes.")
        return

    await db.add_memory(media_type, file_id, content)
    await message.reply_text("✅ Saved! First review scheduled for tomorrow.")

async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_allowed(update):
        return
        
    query = update.callback_query
    await query.answer()
    
    data = query.data
    if data.startswith("review_"):
        parts = data.split("_")
        quality = int(parts[1])
        memory_id = int(parts[2])
        
        memory = await db.get_memory(memory_id)
        if not memory:
            await query.edit_message_reply_markup(reply_markup=None)
            await query.message.reply_text("⚠️ Memory item not found.")
            return

        next_review_date, new_repetition, new_easiness_factor, new_interval = calculate_sm2(
            quality=quality,
            repetition=memory["repetition"],
            easiness_factor=memory["easiness_factor"],
            interval=memory["interval"]
        )

        await db.update_memory(
            memory_id=memory_id,
            next_review_date=next_review_date,
            repetition=new_repetition,
            easiness_factor=new_easiness_factor,
            interval=new_interval
        )

        await query.edit_message_reply_markup(reply_markup=None)
        await query.message.reply_text(f"✅ Updated! Next review in {new_interval} days.")
