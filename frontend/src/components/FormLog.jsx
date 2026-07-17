import { useState, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { submitInteraction, fetchInteractions } from '../redux/interactionsSlice'
import { loadStats, loadHcps } from '../redux/dashboardSlice'

export default function FormLog() {
  const dispatch = useDispatch()
  const { submitting, lastResult, items } = useSelector(s => s.interactions)

  const [form, setForm] = useState({
    hcp_name: '', rep_name: '', interaction_type: 'visit', notes: ''
  })

  useEffect(() => { dispatch(fetchInteractions()) }, [dispatch])

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!form.hcp_name || !form.notes) return
    await dispatch(submitInteraction(form))
    dispatch(fetchInteractions())
    dispatch(loadStats())
    dispatch(loadHcps())
    setForm({ hcp_name: '', rep_name: form.rep_name, interaction_type: 'visit', notes: '' })
  }

  return (
    <div className="card">
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>HCP Name</label>
          <input name="hcp_name" value={form.hcp_name} onChange={handleChange}
            placeholder="Dr. Priya Sharma" required />
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Rep Name</label>
            <input name="rep_name" value={form.rep_name} onChange={handleChange}
              placeholder="Your name" />
          </div>
          <div className="form-group">
            <label>Interaction Type</label>
            <select name="interaction_type" value={form.interaction_type} onChange={handleChange}>
              <option value="visit">In-person Visit</option>
              <option value="call">Phone Call</option>
              <option value="email">Email</option>
              <option value="virtual">Virtual Meeting</option>
            </select>
          </div>
        </div>
        <div className="form-group">
          <label>Notes</label>
          <textarea name="notes" value={form.notes} onChange={handleChange}
            placeholder="Discussed CardioMax efficacy data, distributed 10 samples, HCP was receptive..." required />
        </div>
        <button className="btn-primary" type="submit" disabled={submitting}>
          {submitting ? (
            <><span className="typing-dots"><span></span><span></span><span></span></span> Logging via AI agent...</>
          ) : '📝 Log Interaction'}
        </button>
        <p className="hint">This form calls the same LangGraph log_interaction tool as the chat mode — the LLM summarizes your notes and extracts products, samples & sentiment automatically.</p>
      </form>

      {lastResult && !lastResult.error && (
        <div className="log-item" style={{ marginTop: 20, borderColor: '#c7d2fe', background: '#f8f9ff' }}>
          <div className="top-row">
            <h4>✅ Logged: {lastResult.hcp_name}</h4>
            <span className={`badge ${lastResult.sentiment}`}>{lastResult.sentiment}</span>
          </div>
          <p>{lastResult.summary}</p>
          <div className="meta">Products: {(lastResult.products_discussed || []).join(', ') || '—'}</div>
        </div>
      )}

      <div className="log-list">
        <h4 style={{ marginBottom: 10 }}>Recent Interactions</h4>
        {items.length === 0 && <div className="empty-state">No interactions logged yet.</div>}
        {items.slice(0, 5).map(item => (
          <div className="log-item" key={item.id}>
            <div className="top-row">
              <h4>Interaction #{item.id} — {item.interaction_type}</h4>
              <span className={`badge ${item.sentiment || 'neutral'}`}>{item.sentiment || 'neutral'}</span>
            </div>
            <p>{item.summary}</p>
            <div className="meta">{item.channel} · {new Date(item.created_at).toLocaleString()}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
