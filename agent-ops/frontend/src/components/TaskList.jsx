export default function TaskList({ tasks }) {
  const statusLabel = { pending: '排队', running: '执行中', completed: '完成', failed: '失败' }
  const statusClass = { pending: 'yellow', running: 'blue', completed: 'green', failed: 'red' }

  return (
    <div className="task-list">
      <h3>任务列表</h3>
      {tasks.length === 0 && <p className="empty">暂无任务，创建一个试试</p>}
      {tasks.map(t => (
        <div key={t.id} className={`task-item ${statusClass[t.status] || ''}`}>
          <div className="task-left">
            <span className={`task-status ${statusClass[t.status] || ''}`}>
              {statusLabel[t.status] || t.status}
            </span>
            <span className="task-title">{t.title}</span>
          </div>
          <div className="task-right">
            {t.assigned_agent && <span className="task-agent">🤖 {t.assigned_agent}</span>}
            <span className="task-id">#{t.id}</span>
          </div>
        </div>
      ))}
    </div>
  )
}
