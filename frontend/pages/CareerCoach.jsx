import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User as UserIcon } from 'lucide-react'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import { useCareer } from '../contexts/CareerContext'
import { getApiErrorMessage } from '../services/api'
import * as coachService from '../services/coachService'

export default function CareerCoach() {
  const { targetRole, userSkills } = useCareer()
  const [sessionId, setSessionId] = useState(null)
  const [messages, setMessages] = useState([])
  const [draft, setDraft] = useState('')
  const [isSending, setIsSending] = useState(false)
  const [error, setError] = useState('')
  const scrollRef = useRef(null)

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  const handleSend = async (e) => {
    e.preventDefault()
    const text = draft.trim()
    if (!text || isSending) return

    setMessages((m) => [...m, { role: 'user', content: text }])
    setDraft('')
    setIsSending(true)
    setError('')

    try {
      const result = await coachService.sendChatMessage({
        message: text,
        sessionId,
        targetRole: targetRole || null,
        userSkills: userSkills.length > 0 ? userSkills : null,
      })
      setSessionId(result.session_id)
      setMessages((m) => [...m, { role: 'assistant', content: result.reply }])
    } catch (err) {
      setError(getApiErrorMessage(err))
    } finally {
      setIsSending(false)
    }
  }

  return (
    <DashboardLayout
      title="Career coach"
      subtitle="Ask about learning paths, projects, resume tips, or interview prep."
    >
      <Card padded={false} className="flex flex-col h-[calc(100vh-220px)]">
        <div ref={scrollRef} className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 && (
            <div className="h-full flex flex-col items-center justify-center text-center px-8">
              <Bot size={32} className="text-route mb-3" />
              <p className="text-sm font-medium text-ink mb-1">Ask your career coach anything</p>
              <p className="text-xs text-ink-soft max-w-xs">
                "What should I learn first for {targetRole || 'my target role'}?" or "Review my
                project ideas" are good starting points.
              </p>
            </div>
          )}

          {messages.map((m, i) => (
            <div key={i} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {m.role === 'assistant' && (
                <div className="w-7 h-7 rounded-full bg-route/10 flex items-center justify-center shrink-0">
                  <Bot size={14} className="text-route-dark" />
                </div>
              )}
              <div
                className={`max-w-[75%] rounded-md px-3.5 py-2.5 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-ink text-paper'
                    : 'bg-paper-dim text-ink border border-hairline'
                }`}
              >
                {m.content}
              </div>
              {m.role === 'user' && (
                <div className="w-7 h-7 rounded-full bg-ink/10 flex items-center justify-center shrink-0">
                  <UserIcon size={14} className="text-ink-soft" />
                </div>
              )}
            </div>
          ))}

          {isSending && (
            <div className="flex gap-3">
              <div className="w-7 h-7 rounded-full bg-route/10 flex items-center justify-center shrink-0">
                <Bot size={14} className="text-route-dark" />
              </div>
              <div className="bg-paper-dim border border-hairline rounded-md px-3.5 py-2.5 text-sm text-ink-soft">
                Thinking…
              </div>
            </div>
          )}
        </div>

        {error && (
          <p className="text-sm text-red-600 bg-red-50 border-t border-red-200 px-6 py-2">{error}</p>
        )}

        <form onSubmit={handleSend} className="flex items-center gap-2 border-t border-hairline p-3">
          <input
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            placeholder="Message your career coach…"
            className="flex-1 border border-hairline rounded-md px-3.5 py-2.5 text-sm bg-white focus:border-route/60 outline-none"
          />
          <button
            type="submit"
            disabled={!draft.trim() || isSending}
            className="w-10 h-10 rounded-md bg-route text-white flex items-center justify-center hover:bg-route-dark transition-colors disabled:opacity-50"
          >
            <Send size={16} />
          </button>
        </form>
      </Card>
    </DashboardLayout>
  )
}
