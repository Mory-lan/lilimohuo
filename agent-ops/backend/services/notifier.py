"""通知服务——飞书 Webhook 推送（可扩展企微/钉钉）"""
import httpx
from config import FEISHU_WEBHOOK_URL


class Notifier:
    """多通道通知服务"""

    @staticmethod
    async def send_feishu(title: str, content: str) -> bool:
        """发送飞书机器人消息"""
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(
                    FEISHU_WEBHOOK_URL,
                    json={
                        "msg_type": "interactive",
                        "card": {
                            "header": {
                                "title": {"tag": "plain_text", "content": title},
                                "template": "blue",
                            },
                            "elements": [
                                {
                                    "tag": "markdown",
                                    "content": content,
                                }
                            ],
                        },
                    },
                )
                return resp.status_code == 200
        except Exception:
            return False

    @staticmethod
    async def notify_task_complete(task_id: str, title: str, result: str):
        """任务完成通知"""
        content = f"**任务 ID**: {task_id}\n**标题**: {title}\n**结果**: {result}"
        await Notifier.send_feishu("✅ 任务完成", content)

    @staticmethod
    async def notify_task_failed(task_id: str, title: str, error: str):
        """任务失败通知"""
        content = f"**任务 ID**: {task_id}\n**标题**: {title}\n**错误**: {error}"
        await Notifier.send_feishu("❌ 任务失败", content)

    @staticmethod
    async def notify_fallback(task_id: str, from_agent: str, to_agent: str):
        """故障接管通知"""
        content = f"**任务 ID**: {task_id}\n**原 Agent**: {from_agent}\n**接管 Agent**: {to_agent}"
        await Notifier.send_feishu("🔄 故障接管", content)
