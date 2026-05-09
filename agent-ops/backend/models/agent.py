"""Agent 数据模型"""
from pydantic import BaseModel
from typing import Optional
import uuid


class AgentCreate(BaseModel):
    name: str
    role: str
    capabilities: list[str] = []
    model: str = "deepseek-v4-flash"
    fallback: Optional[str] = None


class Agent(BaseModel):
    id: str
    name: str
    role: str
    status: str = "idle"
    capabilities: list[str] = []
    model: str = "deepseek-v4-flash"
    fallback: Optional[str] = None
    total_tasks: int = 0
    failed_tasks: int = 0
    last_heartbeat: Optional[str] = None

    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex[:8]
