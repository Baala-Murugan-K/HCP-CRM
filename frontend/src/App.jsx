import { useState, useEffect } from 'react'
import { useDispatch } from 'react-redux'
import FormLog from './components/FormLog'
import ChatLog from './components/ChatLog'
import Sidebar from './components/Sidebar'
import StatsBar from './components/StatsBar'
import { fetchInteractions } from './redux/interactionsSlice'
import { loadStats, loadHcps } from './redux/dashboardSlice'

export default function App() {
  const [mode, setMode] = useState('form')
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(fetchInteractions())
    dispatch(loadStats())
    dispatch(loadHcps())
  }, [dispatch])

  return (
    <div className="app-shell">
      <div className="header">
        <div className="header-left">
          <div className="logo-badge">Rx</div>
          <div>
            <h1>Log Interaction — HCP Module</h1>
            <p>AI-First CRM · Field Rep Console</p>
          </div>
        </div>
      </div>

      <StatsBar />

      <div className="main-layout">
        <div>
          <div className="tabs">
            <button className={`tab-btn ${mode === 'form' ? 'active' : ''}`} onClick={() => setMode('form')}>
              📝 Structured Form
            </button>
            <button className={`tab-btn ${mode === 'chat' ? 'active' : ''}`} onClick={() => setMode('chat')}>
              💬 Conversational (AI Agent)
            </button>
          </div>
          {mode === 'form' ? <FormLog /> : <ChatLog />}
        </div>
        <Sidebar />
      </div>
    </div>
  )
}
