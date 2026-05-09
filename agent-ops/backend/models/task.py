"""任务数据模型"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: int = 0
    max_retries: int = 2


class Task(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: str = "pending"
    priority: int = 0
    assigned_agent: Optional[str] = None
    fallback_agent: Optional[str] = None
    result: Optional[str] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 2
    created_at: Optional[str] = None
    finished_at: Optional[str] = None

    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex[:12]
