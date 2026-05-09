"""SQLite 异步数据库连接与初始化"""
import aiosqlite
from config import DATABASE_URL

_db = None


async def get_db() -> aiosqlite.Connection:
    global _db
    if _db is None:
        _db = await aiosqlite.connect(
            DATABASE_URL.replace("sqlite+aiosqlite:///", ""),
            check_same_thread=False,
        )
        _db.row_factory = aiosqlite.Row
        await _init_tables(_db)
    return _db


async def _init_tables(db: aiosqlite.Connection):
    await db.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT DEFAULT 'idle',
            capabilities TEXT DEFAULT '[]',
            total_tasks INTEGER DEFAULT 0,
            failed_tasks INTEGER DEFAULT 0,
            last_heartbeat TEXT
        )
    """)
    await db.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            priority INTEGER DEFAULT 0,
            assigned_agent TEXT,
            fallback_agent TEXT,
            result TEXT,
            error TEXT,
            retry_count INTEGER DEFAULT 0,
            max_retries INTEGER DEFAULT 2,
            created_at TEXT DEFAULT (datetime('now')),
            finished_at TEXT,
            FOREIGN KEY (assigned_agent) REFERENCES agents(id)
        )
    """)
    await db.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY,
            task_id TEXT NOT NULL,
            summary TEXT,
            metrics TEXT DEFAULT '{}',
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (task_id) REFERENCES tasks(id)
        )
    """)
    await db.commit()


async def close_db():
    global _db
    if _db:
        await _db.close()
        _db = None
