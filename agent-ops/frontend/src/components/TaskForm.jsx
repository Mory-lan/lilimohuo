import { useState } from 'react'

export default function TaskForm({ onCreated }) {
  const [title, setTitle] = useState('')
  const [desc, setDesc] = useState('')
  const [priority, setPriority] = useState(0)
  const [loading, setLoading] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    if (!title.trim()) return
    setLoading(true)
    try {
      await fetch('/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, description: desc, priority }),
      })
      setTitle('')
      setDesc('')
      onCreated()
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="task-form" onSubmit={submit}>
      <h3>创建新任务</h3>
      <div className="form-row">
        <input
          placeholder="任务标题（如：发送本周运营周报）"
          value={title}
          onChange={e => setTitle(e.target.value)}
          required
        />
      </div>
      <div className="form-row">
        <textarea
          placeholder="任务描述（可选）"
          value={desc}
          onChange={e => setDesc(e.target.value)}
          rows={2}
        />
      </div>
      <div className="form-row inline">
        <label>优先级</label>
        <select value={priority} onChange={e => setPriority(Number(e.target.value))}>
          <option value={0}>普通</option>
          <option value={1}>高</option>
          <option value={2}>紧急</option>
        </select>
        <button type="submit" disabled={loading}>
          {loading ? '提交中...' : '创建任务'}
        </button>
      </div>
    </form>
  )
}
