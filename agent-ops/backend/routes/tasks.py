"""任务管理 API"""
from fastapi import APIRouter, HTTPException
from models.task import TaskCreate, Task
from database import get_db
from services.notifier import Notifier
from services.queue import QueueItem
from agents.orchestration import OrchestrationEngine
from typing import Optional

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

# 由 main.py 注入
_engine: Optional[OrchestrationEngine] = None
_queue = None


def init(engine: OrchestrationEngine, queue):
    global _engine, _queue
    _engine = engine
    _queue = queue


@router.post("")
async def create_task(body: TaskCreate):
    task_id = Task.new_id()
    db = await get_db()
    await db.execute(
        "INSERT INTO tasks (id, title, description, status, priority, max_retries) VALUES (?, ?, ?, 'pending', ?, ?)",
        [task_id, body.title, body.description, body.priority, body.max_retries],
    )
    await db.commit()

    # 入队
    item = QueueItem(
        priority=body.priority,
        task_id=task_id,
        title=body.title,
        description=body.description or "",
        max_retries=body.max_retries,
    )
    _queue.enqueue(item)

    return {"task_id": task_id, "status": "pending"}


@router.get("")
async def list_tasks(status: Optional[str] = None):
    db = await get_db()
    if status:
        rows = await db.execute_fetchall(
            "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC", [status]
        )
    else:
        rows = await db.execute_fetchall("SELECT * FROM tasks ORDER BY created_at DESC")
    return [dict(r) for r in rows]


@router.get("/{task_id}")
async def get_task(task_id: str):
    db = await get_db()
    row = await db.execute_fetchall("SELECT * FROM tasks WHERE id = ?", [task_id])
    if not row:
        raise HTTPException(status_code=404, detail="任务不存在")
    return dict(row[0])
