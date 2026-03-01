# 🧠 MemoryHelper

MemoryHelper is a personal spaced-repetition memory assistant built as a Telegram Bot. It allows you to effortlessly capture text, photos, and voice notes, and automatically schedules review sessions using the SuperMemo-2 (SM-2) algorithm to ensure long-term retention.

## 🚀 Features
- **Frictionless Input**: Send text, photos (with or without captions), or voice notes directly via Telegram.
- **Smart Scheduling**: Uses the SM-2 algorithm to calculate optimal review intervals.
- **Push Notifications**: Sends you items to review when they are due.
- **Multimedia Support**: Remembers Telegram `file_id`s to natively resend photos and voice notes without heavy local storage.
- **Private & Secure**: Hardcoded to only respond to your specific Telegram User ID.

## 🛠️ Prerequisites
- Python 3.11+
- Docker & Docker Compose (for deployment)
- A Telegram Bot Token (from [@BotFather](https://t.me/botfather))

## ⚙️ Environment Variables
Create a `.env` file in the root directory:
```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
ALLOWED_USER_ID=your_personal_telegram_user_id
DB_PATH=data/memoryhelper.db
```

## 🏃‍♂️ Quick Start (Local Development)
1. Clone the repository and navigate to the directory.
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run the bot: `python src/main.py`

## 🐳 Deployment (Docker)
1. Ensure your `.env` is set up.
2. Run: `docker-compose up -d --build`