"""任务路由引擎——根据用户意图选择 Agent"""
import re
from typing import Optional
from agents.base import BaseAgent


class AgentRouter:
    """基于关键词 + 角色匹配的意图路由"""

    ROUTE_RULES = {
        "content": {
            "keywords": ["写", "文案", "翻译", "文章", "内容", "生成", "创作", "摘要", "总结", "报告"],
            "role": "content",
        },
        "outreach": {
            "keywords": ["发送", "推送", "通知", "消息", "邮件", "触达", "客户", "群发"],
            "role": "outreach",
        },
        "monitor": {
            "keywords": ["监控", "数据", "分析", "检测", "异常", "报表", "统计", "指标"],
            "role": "monitor",
        },
    }

    @classmethod
    def route(cls, task_title: str, task_description: str, agents: dict[str, BaseAgent]) -> Optional[BaseAgent]:
        """根据任务标题和描述，路由到最合适的 Agent"""
        text = f"{task_title} {task_description or ''}".lower()

        best_score = 0
        best_role = None

        for route_name, rule in cls.ROUTE_RULES.items():
            score = sum(1 for kw in rule["keywords"] if kw in text)
            if score > best_score:
                best_score = score
                best_role = rule["role"]

        if best_role and best_score > 0:
            for agent in agents.values():
                if agent.role == best_role and agent.status != "error":
                    return agent

        # 兜底：通用 Agent
        for agent in agents.values():
            if agent.role == "general":
                return agent

        return None
