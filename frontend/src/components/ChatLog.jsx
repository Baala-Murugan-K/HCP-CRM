import { useState, useRef, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { addUserMessage, sendMessage } from '../redux/chatSlice'
import { loadStats, loadHcps } from '../redux/dashboardSlice'

const SUGGESTIONS = [
  'Log a visit with Dr. Arjun Rao, neurologist, discussed NeuroCare, gave 5 samples, positive',
  'Show me my past interactions with Dr. Priya Sharma',
  'What should I discuss next time with Dr. Priya Sharma?',
]

export default function ChatLog() {
  const dispatch = useDispatch()
  const { messages, loading } = useSelector(s => s.chat)
  const [input, setInput] = useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleSend = async (text) => {
    const value = text ?? input
    if (!value.trim() || loading) return
    dispatch(addUserMessage(value))
    setInput('')
    await dispatch(sendMessage(value))
    dispatch(loadStats())
    dispatch(loadHcps())
  }

  const handleKey = (e) => { if (e.key === 'Enter') handleSend() }

  return (
    <div className="card">
      <div className="chat-window">
        {messages.map((m, i) => (
          <div key={i} className={`msg-wrap ${m.role === 'user' ? 'user' : 'ai'}`}>
            <div className={`msg ${m.role === 'user' ? 'user' : 'ai'}`}>{m.text}</div>
            {m.tools && m.tools.length > 0 && (
              <div className="tool-trace">
                {m.tools.map((t, ti) => (
                  <span className="tool-chip" key={ti}>🔧 {t}</span>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="msg-wrap ai">
            <div className="msg ai">
              <span className="typing-dots"><span></span><span></span><span></span></span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="suggestion-chips">
        {SUGGESTIONS.map((s, i) => (
          <span className="suggestion-chip" key={i} onClick={() => handleSend(s)}>{s.length > 40 ? s.slice(0, 40) + '…' : s}</span>
        ))}
      </div>

      <div className="chat-input-row">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder='Type a message, or tap a suggestion above...'
        />
        <button className="btn-primary" onClick={() => handleSend()} disabled={loading}>Send</button>
      </div>
      <p className="hint">Powered by a LangGraph agent (Groq llama-3.3-70b-versatile) with 5 tools: log_interaction, edit_interaction, get_hcp_history, schedule_followup, suggest_talking_points. Each AI reply shows which tool(s) fired.</p>
    </div>
  )
}
