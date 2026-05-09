export default function Dashboard({ agents, tasks }) {
  const total = tasks.length
  const done = tasks.filter(t => t.status === 'completed').length
  const failed = tasks.filter(t => t.status === 'failed').length
  const pending = tasks.filter(t => t.status === 'pending').length
  const online = agents.filter(a => a.status !== 'error').length

  return (
    <div className="dashboard">
      <div className="cards">
        <div className="card">
          <div className="card-num">{online}/{agents.length}</div>
          <div className="card-label">Agent 在线</div>
        </div>
        <div className="card">
          <div className="card-num">{total}</div>
          <div className="card-label">任务总数</div>
        </div>
        <div className="card green">
          <div className="card-num">{done}</div>
          <div className="card-label">已完成</div>
        </div>
        <div className="card yellow">
          <div className="card-num">{pending}</div>
          <div className="card-label">排队中</div>
        </div>
        <div className="card red">
          <div className="card-num">{failed}</div>
          <div className="card-label">失败</div>
        </div>
      </div>

      <h3>Agent 状态</h3>
      <div className="agent-mini-list">
        {agents.map(a => (
          <div key={a.id} className={`agent-mini ${a.status}`}>
            <span className="agent-dot" />
            <strong>{a.name}</strong>
            <span className="agent-role">{a.role}</span>
            <span className="agent-stats">任务 {a.total_tasks} / 失败 {a.failed_tasks}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
