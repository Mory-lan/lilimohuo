export default function AgentPanel({ agents }) {
  return (
    <div className="agent-panel">
      {agents.map(a => (
        <div key={a.id} className={`agent-card ${a.status}`}>
          <div className="agent-card-header">
            <span className={`status-badge ${a.status}`}>{a.status}</span>
            <h3>{a.name}</h3>
            <span className="role-tag">{a.role}</span>
          </div>
          <div className="agent-card-body">
            <div className="stat-row">
              <span>模型</span><span>{a.model}</span>
            </div>
            <div className="stat-row">
              <span>总任务</span><span>{a.total_tasks}</span>
            </div>
            <div className="stat-row">
              <span>失败</span><span>{a.failed_tasks}</span>
            </div>
            <div className="stat-row">
              <span>能力</span>
              <span className="caps">{(a.capabilities || []).join(', ') || '通用'}</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
