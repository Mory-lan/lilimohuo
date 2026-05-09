"""AgentOps — 多 Agent 协同运营自动化系统 入口"""
import asyncio
import json
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import AGENTS, HOST, PORT
from database import get_db, close_db
from agents.base import ContentAgent, OutreachAgent, MonitorAgent, GeneralAgent
from agents.orchestration import OrchestrationEngine
from services.queue import TaskQueue
from services.notifier import Notifier
from routes import tasks, agents, reports


# ---- Agent 工厂 ----
AGENT_FACTORY = {
    "content": ContentAgent,
    "outreach": OutreachAgent,
    "monitor": MonitorAgent,
    "general": GeneralAgent,
}


def build_agents(configs: list[dict]) -> dict:
    """根据配置构建 Agent 实例"""
    result = {}
    for cfg in configs:
        cls = AGENT_FACTORY.get(cfg["role"], GeneralAgent)
        instance = cls(
            agent_id=cfg["id"],
            name=cfg["name"],
            role=cfg["role"],
            capabilities=cfg.get("capabilities", []),
            model=cfg.get("model", "deepseek-v4-flash"),
        )
        result[cfg["id"]] = instance
    return result


# ---- 全局变量 ----
engine: OrchestrationEngine = None
queue: TaskQueue = None


# ---- 启动 / 关闭 ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    global engine, queue

    # 启动
    db = await get_db()
    engine = OrchestrationEngine(build_agents(AGENTS))
    queue = TaskQueue()

    # 把 Agent 注册到数据库
    for agent in engine.agents.values():
        await db.execute(
            "INSERT OR REPLACE INTO agents (id, name, role, capabilities) VALUES (?, ?, ?, ?)",
            [agent.id, agent.name, agent.role, json.dumps(agent.capabilities)],
        )
    await db.commit()

    # 注入依赖到路由
    tasks.init(engine, queue)
    agents.init(engine)

    # 队列处理器
    async def handle_task(item):
        result = await engine.execute(
            task_id=item.task_id,
            title=item.title,
            description=item.description,
            max_retries=item.max_retries,
        )
        db2 = await get_db()
        status = "completed" if not result.get("error") else "failed"
        await db2.execute(
            "UPDATE tasks SET status = ?, result = ?, error = ?, assigned_agent = ?, finished_at = datetime('now') WHERE id = ?",
            [
                status,
                json.dumps(result, ensure_ascii=False),
                result.get("error"),
                result.get("routed_agent"),
                item.task_id,
            ],
        )

        # 生成报告
        if status == "completed":
            report_id = uuid.uuid4().hex[:12]
            await db2.execute(
                "INSERT INTO reports (id, task_id, summary, metrics) VALUES (?, ?, ?, ?)",
                [
                    report_id,
                    item.task_id,
                    result.get("output", f"任务 {item.title} 已完成"),
                    json.dumps(result.get("metrics", {}), ensure_ascii=False),
                ],
            )
            await Notifier.notify_task_complete(item.task_id, item.title, result.get("output", ""))
        else:
            await Notifier.notify_task_failed(item.task_id, item.title, result.get("error", "未知错误"))

        await db2.commit()

    queue.set_handler(handle_task)
    asyncio.create_task(queue.start())

    print(f"🚀 AgentOps 已启动 → http://{HOST}:{PORT}")
    print(f"📋 API 文档 → http://{HOST}:{PORT}/docs")

    yield

    # 关闭
    queue.stop()
    await close_db()


# ---- FastAPI App ----
app = FastAPI(
    title="AgentOps",
    description="多 Agent 协同运营自动化系统",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router)
app.include_router(agents.router)
app.include_router(reports.router)


@app.get("/")
async def root():
    return {
        "service": "AgentOps",
        "version": "1.0.0",
        "agents": len(engine.agents) if engine else 0,
        "queue_size": queue.size if queue else 0,
    }


@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "agents": engine.get_agent_status() if engine else [],
        "queue_pending": queue.size if queue else 0,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
