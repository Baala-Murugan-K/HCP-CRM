import { useSelector } from 'react-redux'

export default function StatsBar() {
  const { stats } = useSelector(s => s.dashboard)

  const cards = [
    { icon: '📋', value: stats.total_interactions, label: 'Total Interactions' },
    { icon: '👨‍⚕️', value: stats.total_hcps, label: 'HCPs Engaged' },
    { icon: '😊', value: stats.positive_sentiment, label: 'Positive Sentiment' },
    { icon: '📅', value: stats.follow_ups_scheduled, label: 'Follow-ups Scheduled' },
  ]

  return (
    <div className="stats-row">
      {cards.map((c, i) => (
        <div className="stat-card" key={i}>
          <div className="icon">{c.icon}</div>
          <div className="value">{c.value}</div>
          <div className="label">{c.label}</div>
        </div>
      ))}
    </div>
  )
}
