"""报告 API"""
from fastapi import APIRouter, HTTPException
from database import get_db

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{task_id}")
async def get_report(task_id: str):
    db = await get_db()
    rows = await db.execute_fetchall(
        "SELECT * FROM reports WHERE task_id = ? ORDER BY created_at DESC LIMIT 1",
        [task_id],
    )
    if not rows:
        raise HTTPException(status_code=404, detail="报告不存在")
    return dict(rows[0])


@router.get("")
async def list_reports():
    db = await get_db()
    rows = await db.execute_fetchall(
        "SELECT r.*, t.title as task_title FROM reports r "
        "JOIN tasks t ON r.task_id = t.id ORDER BY r.created_at DESC LIMIT 50"
    )
    return [dict(r) for r in rows]
