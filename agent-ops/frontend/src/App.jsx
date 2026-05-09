import { useState, useEffect } from 'react'
import Dashboard from './components/Dashboard'
import AgentPanel from './components/AgentPanel'
import TaskForm from './components/TaskForm'
import TaskList from './components/TaskList'

const API = '/api'

export default function App() {
  const [tab, setTab] = useState('dashboard')
  const [agents, setAgents] = useState([])
  const [tasks, setTasks] = useState([])
  const [health, setHealth] = useState(null)

  const refresh = async () => {
    try {
      const [aRes, tRes, hRes] = await Promise.all([
        fetch(`${API}/agents`),
        fetch(`${API}/tasks`),
        fetch(`${API}/health`),
      ])
      setAgents(await aRes.json())
      setTasks(await tRes.json())
      setHealth(await hRes.json())
    } catch {}
  }

  useEffect(() => { refresh(); const i = setInterval(refresh, 3000); return () => clearInterval(i) }, [])

  return (
    <div className="app">
      <header className="app-header">
        <h1>🤖 AgentOps</h1>
        <span className="subtitle">多 Agent 协同运营自动化</span>
        <span className={`status-dot ${health?.status === 'healthy' ? 'green' : 'red'}`} />
      </header>

      <nav className="tabs">
        {['dashboard', 'tasks', 'agents'].map(t => (
          <button key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>
            {t === 'dashboard' ? '📊 总览' : t === 'tasks' ? '📋 任务' : '👥 Agent'}
          </button>
        ))}
      </nav>

      <main>
        {tab === 'dashboard' && <Dashboard agents={agents} tasks={tasks} />}
        {tab === 'tasks' && (
          <>
            <TaskForm onCreated={refresh} />
            <TaskList tasks={tasks} />
          </>
        )}
        {tab === 'agents' && <AgentPanel agents={agents} />}
      </main>
    </div>
  )
}
