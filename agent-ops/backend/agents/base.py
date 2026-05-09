"""Agent 基类——所有 Agent 的抽象父类"""
import asyncio
import json
from abc import ABC, abstractmethod
from datetime import datetime


class BaseAgent(ABC):
    """Agent 基类，定义统一的执行接口"""

    def __init__(self, agent_id: str, name: str, role: str, capabilities: list[str], model: str):
        self.id = agent_id
        self.name = name
        self.role = role
        self.capabilities = capabilities
        self.model = model
        self.status = "idle"
        self.total_tasks = 0
        self.failed_tasks = 0
        self.last_heartbeat = None

    @abstractmethod
    async def execute(self, task: dict) -> dict:
        """执行任务，返回结果字典。子类必须实现"""
        ...

    async def run(self, task: dict) -> dict:
        """带状态管理的执行包装器"""
        self.status = "busy"
        self.total_tasks += 1
        start_time = datetime.now()
        try:
            result = await self.execute(task)
            self.status = "idle"
            self.last_heartbeat = datetime.now().isoformat()
            result["agent_id"] = self.id
            result["latency_ms"] = int((datetime.now() - start_time).total_seconds() * 1000)
            return result
        except Exception as e:
            self.status = "error"
            self.failed_tasks += 1
            self.last_heartbeat = datetime.now().isoformat()
            return {
                "agent_id": self.id,
                "error": str(e),
                "latency_ms": int((datetime.now() - start_time).total_seconds() * 1000),
            }

    def heartbeat(self):
        self.last_heartbeat = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "status": self.status,
            "capabilities": self.capabilities,
            "model": self.model,
            "total_tasks": self.total_tasks,
            "failed_tasks": self.failed_tasks,
            "last_heartbeat": self.last_heartbeat,
        }


# ---- 内置 Agent 实现 ----


class ContentAgent(BaseAgent):
    """内容 Agent：文案生成、翻译、摘要"""

    async def execute(self, task: dict) -> dict:
        await asyncio.sleep(1.2)  # 模拟 LLM 调用
        title = task.get("title", "")
        return {
            "status": "completed",
            "output": f"[{self.name}] 已完成内容生成任务：{title}",
            "content": f"针对「{title}」的内容创作已完成。此处为模拟输出——实际生产环境将调用 LLM API 生成完整文案。",
        }


class OutreachAgent(BaseAgent):
    """触达 Agent：消息推送、邮件发送"""

    async def execute(self, task: dict) -> dict:
        await asyncio.sleep(0.8)
        return {
            "status": "completed",
            "output": f"[{self.name}] 已通过模拟通道推送「{task.get('title', '')}」",
            "channel": "feishu_webhook",
        }


class MonitorAgent(BaseAgent):
    """监控 Agent：数据分析、异常检测"""

    async def execute(self, task: dict) -> dict:
        await asyncio.sleep(1.5)
        return {
            "status": "completed",
            "output": f"[{self.name}] 数据监控报告已生成",
            "metrics": {
                "data_points": 12580,
                "anomalies": 2,
                "health_score": 94.3,
            },
        }


class GeneralAgent(BaseAgent):
    """通用 Agent：兜底处理各类任务"""

    async def execute(self, task: dict) -> dict:
        await asyncio.sleep(0.5)
        return {
            "status": "completed",
            "output": f"[{self.name}] 通用任务「{task.get('title', '')}」已完成",
        }
