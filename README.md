[README.md](https://github.com/user-attachments/files/27557120/README.md)
# AgentOps — 多 Agent 协同运营自动化系统

一个完整可运行的 MVP，实现多 Agent 协同调度、任务队列、故障接管与报告生成。

## 架构概览

```
用户自然语言指令
       ↓
  路由层（意图识别）
       ↓
  任务拆解 & 入队
       ↓
  ┌─────────────────────────┐
  │  多 Agent 异步并发执行    │
  │  Agent A    Agent B      │
  │  (内容)    (触达)  ...   │
  └─────────────────────────┘
       ↓
  编排层 结果聚合
       ↓
  通知（飞书/企微）+ SQLite 留痕
```

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | FastAPI + Python 3.10+ |
| 前端 | React 18 + Vite |
| 数据库 | SQLite（异步 aiosqlite） |
| 任务队列 | asyncio + 自定义优先级队列 |
| 通知 | 飞书 Webhook（可扩展企业微信/钉钉） |

## 快速启动

### 后端

```bash
cd backend
pip install -r requirements.txt
python main.py
```

API 文档自动生成：`http://localhost:8000/docs`

### 前端

```bash
cd frontend
npm install
npm run dev
```

控制台：`http://localhost:5173`

## 核心功能

- **多 Agent 注册与管理**：每个 Agent 有独立的角色定义、能力标记、状态监控
- **智能任务路由**：根据用户意图自动选择合适的 Agent
- **任务队列与并发**：支持异步多 Agent 并行执行，长链推理任务支持多轮 Refinement
- **故障自动接管**：Agent 不可用时自动切换备用 Agent，避免单点阻断
- **报告生成**：任务完成后自动生成执行摘要
- **通知推送**：飞书 Webhook 实时通知任务状态
- **可视化控制台**：React 前端实时展示 Agent 状态、任务进度

## 项目结构

```
agent-ops/
├── README.md
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置项
│   ├── database.py          # SQLite 异步连接
│   ├── requirements.txt
│   ├── models/
│   │   ├── task.py          # 任务数据模型
│   │   └── agent.py         # Agent 数据模型
│   ├── agents/
│   │   ├── base.py          # Agent 基类
│   │   ├── router.py        # 任务路由引擎
│   │   └── orchestration.py # 多 Agent 编排
│   ├── routes/
│   │   ├── tasks.py         # 任务 API
│   │   ├── agents.py        # Agent 管理 API
│   │   └── reports.py       # 报告 API
│   └── services/
│       ├── notifier.py      # 通知服务
│       └── queue.py         # 任务队列
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── components/
        │   ├── Dashboard.jsx
        │   ├── AgentPanel.jsx
        │   ├── TaskForm.jsx
        │   └── TaskList.jsx
        └── styles/
            └── app.css
```

## License

MIT
