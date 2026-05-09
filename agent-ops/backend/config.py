# AgentOps 后端配置

# 服务配置
HOST = "0.0.0.0"
PORT = 8000

# 数据库
DATABASE_URL = "sqlite+aiosqlite:///./agentops.db"

# 飞书 Webhook（替换为实际地址）
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/your-webhook-token"

# Agent 配置
AGENTS = [
    {
        "id": "content_agent",
        "name": "内容 Agent",
        "role": "content",
        "description": "负责文案生成、内容创作、翻译等文本任务",
        "capabilities": ["text_generation", "translation", "summarization"],
        "model": "deepseek-v4-pro",
        "fallback": "general_agent"
    },
    {
        "id": "outreach_agent",
        "name": "触达 Agent",
        "role": "outreach",
        "description": "负责客户触达、消息推送、邮件发送等沟通任务",
        "capabilities": ["messaging", "email", "notification"],
        "model": "deepseek-v4-flash",
        "fallback": "general_agent"
    },
    {
        "id": "monitor_agent",
        "name": "监控 Agent",
        "role": "monitor",
        "description": "负责数据监控、异常检测、报表分析",
        "capabilities": ["data_analysis", "anomaly_detection", "reporting"],
        "model": "deepseek-v4-pro",
        "fallback": "general_agent"
    },
    {
        "id": "general_agent",
        "name": "通用 Agent",
        "role": "general",
        "description": "兜底 Agent，处理未被专门 Agent 覆盖的任务",
        "capabilities": ["general_purpose"],
        "model": "deepseek-v4-flash",
        "fallback": None
    }
]

# 任务队列配置
QUEUE_MAX_SIZE = 100
QUEUE_POLL_INTERVAL = 0.5  # 秒
