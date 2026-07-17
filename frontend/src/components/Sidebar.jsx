import { useSelector } from 'react-redux'

const initials = (name) => name.split(' ').filter(Boolean).slice(0, 2).map(w => w[0]).join('').toUpperCase()

const TOOLS = [
  { name: 'log_interaction', desc: 'Capture + summarize a visit' },
  { name: 'edit_interaction', desc: 'Modify a logged entry' },
  { name: 'get_hcp_history', desc: 'Pull past interactions' },
  { name: 'schedule_followup', desc: 'Set next visit date' },
  { name: 'suggest_talking_points', desc: 'AI next-visit prep' },
]

export default function Sidebar() {
  const { hcps } = useSelector(s => s.dashboard)

  return (
    <div className="sidebar-card">
      <div className="card" style={{ marginBottom: 16 }}>
        <div className="sidebar-title">HCPs on File</div>
        {hcps.length === 0 && (
          <div className="empty-state">No HCPs logged yet.<br />Log your first interaction to see them here.</div>
        )}
        {hcps.map(h => (
          <div className="hcp-item" key={h.id}>
            <div className="hcp-avatar">{initials(h.name)}</div>
            <div className="hcp-info">
              <h5>{h.name}</h5>
              <span>{h.specialty || 'Specialty not set'}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="sidebar-title">LangGraph Agent Tools</div>
        <div className="tools-legend">
          {TOOLS.map(t => (
            <div className="tools-legend-item" key={t.name}>
              <span className="dot" />
              <span><strong style={{ color: '#374151' }}>{t.name}</strong> — {t.desc}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
