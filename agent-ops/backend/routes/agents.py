"""Agent 管理 API"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from models.agent import AgentCreate
from database import get_db
from agents.orchestration import OrchestrationEngine

router = APIRouter(prefix="/api/agents", tags=["agents"])

_engine: Optional[OrchestrationEngine] = None


def init(engine: OrchestrationEngine):
    global _engine
    _engine = engine


@router.get("")
async def list_agents():
    return _engine.get_agent_status() if _engine else []


@router.get("/{agent_id}")
async def get_agent(agent_id: str):
    if not _engine:
        raise HTTPException(status_code=503)
    for a in _engine.agents.values():
        if a.id == agent_id:
            return a.to_dict()
    raise HTTPException(status_code=404, detail="Agent 不存在")


@router.post("/{agent_id}/heartbeat")
async def heartbeat(agent_id: str):
    if not _engine or agent_id not in _engine.agents:
        raise HTTPException(status_code=404)
    _engine.agents[agent_id].heartbeat()
    db = await get_db()
    await db.execute(
        "UPDATE agents SET last_heartbeat = datetime('now') WHERE id = ?",
        [agent_id],
    )
    await db.commit()
    return {"ok": True}
