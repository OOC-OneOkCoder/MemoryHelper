import aiosqlite
import os
from datetime import datetime, timedelta

# Get DB path from environment or use default
DB_PATH = os.environ.get("DB_PATH", "data/memoryhelper.db")

async def init_db():
    """Initialize the database and create tables if they don't exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                media_type TEXT NOT NULL,
                file_id TEXT,
                content TEXT,
                next_review_date DATETIME NOT NULL,
                repetition INTEGER DEFAULT 0,
                easiness_factor REAL DEFAULT 2.5,
                interval INTEGER DEFAULT 0,
                created_at DATETIME NOT NULL
            )
        """)
        await db.commit()

async def add_memory(media_type: str, file_id: str | None, content: str | None):
    """Add a new memory item to the database."""
    # First review is scheduled for tomorrow
    next_review_date = datetime.now() + timedelta(days=1)
    
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO memories 
            (media_type, file_id, content, next_review_date, created_at) 
            VALUES (?, ?, ?, ?, ?)
            """,
            (media_type, file_id, content, next_review_date, datetime.now())
        )
        await db.commit()

async def get_due_memories() -> list[dict]:
    """Retrieve all memories that are due for review."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM memories WHERE next_review_date <= ?",
            (datetime.now(),)
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def get_memory(memory_id: int) -> dict | None:
    """Retrieve a specific memory by ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def update_memory(
    memory_id: int, 
    next_review_date: datetime, 
    repetition: int, 
    easiness_factor: float, 
    interval: int
):
    """Update a memory item with new SM-2 values."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            UPDATE memories 
            SET next_review_date = ?, repetition = ?, easiness_factor = ?, interval = ?
            WHERE id = ?
            """,
            (next_review_date, repetition, easiness_factor, interval, memory_id)
        )
        await db.commit()
