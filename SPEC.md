# 🏗️ MemoryHelper - Technical Specification

## 1. Core Architecture
- **Language:** Python 3.11+
- **Framework:** `python-telegram-bot` (v20+, strict use of `async`/`await`).
- **Database:** SQLite (using `aiosqlite` for async database operations).
- **Background Tasks:** `APScheduler` (AsyncIOScheduler) to check for due reviews.

## 2. Database Schema
Table: `memories`
- `id` (INTEGER PRIMARY KEY)
- `media_type` (TEXT): 'text', 'photo', or 'voice'.
- `file_id` (TEXT NULL): Telegram file ID for photos/voice. Null if type is 'text'.
- `content` (TEXT NULL): The text jotted down, or the caption for a photo.
- `next_review_date` (DATETIME): When the item is next due.
- `repetition` (INTEGER): SM-2 consecutive correct recalls (Default: 0).
- `easiness_factor` (REAL): SM-2 easiness factor (Default: 2.5).
- `interval` (INTEGER): SM-2 interval in days (Default: 0).
- `created_at` (DATETIME): Creation timestamp.

## 3. Core Workflows
### A. Capture Flow (Input)
- Bot receives a message.
- **Security Check:** If `message.from_user.id` != `ALLOWED_USER_ID`, drop silently.
- Detect media type.
- Insert into SQLite with default SM-2 values and `next_review_date` = tomorrow.
- Reply: *"Saved! First review scheduled for tomorrow."*

### B. Review Flow (Output)
- `APScheduler` runs every hour (or day) checking for `next_review_date <= datetime.now()`.
- Bot sends the item back to the user.
- If it's a photo/voice, bot uses `send_photo` or `send_voice` with the stored `file_id` and `content` as caption.
- Appends an Inline Keyboard with 3 buttons:
  - `[🟢 Easy]` (Callback data: `review_5_<id>`)
  - `[🟡 Hard]` (Callback data: `review_3_<id>`)
  - `[🔴 Forgot]` (Callback data: `review_1_<id>`)

### C. Update Flow (SM-2 Algorithm)
- User clicks an inline button triggering a callback query.
- Extract `quality` (1, 3, or 5) and `id` from callback data.
- **SM-2 Logic:**
  - If `quality >= 3` (Remembered):
    - If `repetition == 0`: `interval = 1`
    - If `repetition == 1`: `interval = 6`
    - If `repetition > 1`: `interval = round(old_interval * easiness_factor)`
    - `repetition += 1`
  - If `quality < 3` (Forgot):
    - `repetition = 0`
    - `interval = 1`
  - `easiness_factor = max(1.3, old_easiness_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))`
- Calculate new `next_review_date` = `datetime.now() + timedelta(days=interval)`.
- Update SQLite row.
- Edit original message to remove buttons and append: *"Updated! Next review in X days."*

## 4. AI Coding Rules (Vibe Guidelines)
- **Modularity:** Separate database logic, bot handlers, and SM-2 math into different files (e.g., `src/db.py`, `src/handlers.py`, `src/sm2.py`).
- **Async First:** Never use blocking synchronous calls. Use `aiosqlite`.
- **Error Handling:** Gracefully handle Telegram API exceptions (e.g., if a file_id expires or network drops).