"""多 Agent 编排引擎——任务执行与故障接管"""
import json
import asyncio
from typing import Optional
from agents.base import BaseAgent
from agents.router import AgentRouter


class OrchestrationEngine:
    """核心编排引擎：路由 → 执行 → 故障接管 → 结果聚合"""

    def __init__(self, agents: dict[str, BaseAgent]):
        self.agents = agents

    async def execute(
        self,
        task_id: str,
        title: str,
        description: str = "",
        max_retries: int = 2,
    ) -> dict:
        """执行一个任务，含自动故障接管"""
        # 1. 路由
        primary_agent = AgentRouter.route(title, description, self.agents)
        if not primary_agent:
            return {
                "task_id": task_id,
                "status": "failed",
                "error": "无可用的 Agent 处理该任务",
            }

        # 2. 执行（含重试）
        task = {"task_id": task_id, "title": title, "description": description}
        result = await self._run_with_fallback(primary_agent, task, max_retries)

        # 3. 聚合
        result["task_id"] = task_id
        result["routed_agent"] = primary_agent.id
        return result

    async def _run_with_fallback(
        self,
        agent: BaseAgent,
        task: dict,
        max_retries: int,
        attempt: int = 0,
    ) -> dict:
        """尝试执行，失败时切换到 fallback Agent"""
        result = await agent.run(task)

        if result.get("error"):
            fallback_id = None
            for cfg in []:  # fallback 由 config 注入
                pass

            # 查找 fallback Agent
            fallback = self._find_fallback(agent)
            if fallback and attempt < max_retries:
                task["_retry"] = attempt + 1
                task["_previous_error"] = result.get("error")
                task["_previous_agent"] = agent.id
                return await self._run_with_fallback(fallback, task, max_retries, attempt + 1)

            result["fallback_used"] = None
            result["retries"] = attempt
            return result

        result["retries"] = attempt
        return result

    def _find_fallback(self, agent: BaseAgent) -> Optional[BaseAgent]:
        """查找故障接管 Agent"""
        # 优先用通用 Agent
        for a in self.agents.values():
            if a.role == "general" and a.id != agent.id and a.status != "error":
                return a
        # 其次找任何可用 Agent
        for a in self.agents.values():
            if a.id != agent.id and a.status != "error":
                return a
        return None

    async def execute_parallel(self, subtasks: list[dict]) -> list[dict]:
        """并发执行多个子任务"""
        coros = [
            self.execute(
                task_id=st["task_id"],
                title=st["title"],
                description=st.get("description", ""),
                max_retries=st.get("max_retries", 2),
            )
            for st in subtasks
        ]
        return await asyncio.gather(*coros)

    def get_agent_status(self) -> list[dict]:
        return [a.to_dict() for a in self.agents.values()]
