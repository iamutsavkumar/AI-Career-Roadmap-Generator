import { useState } from 'react'
import { ChevronDown } from 'lucide-react'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import Button from '../components/Button'
import { useCareer } from '../contexts/CareerContext'
import { getApiErrorMessage } from '../services/api'
import * as coachService from '../services/coachService'

const TABS = ['technical', 'behavioral', 'project', 'hr']
const TAB_LABELS = { technical: 'Technical', behavioral: 'Behavioral', project: 'Project', hr: 'HR' }

const DIFFICULTY_TONE = {
  Beginner: 'text-sage',
  Intermediate: 'text-amber',
  Advanced: 'text-route-dark',
}

function QuestionCard({ q }) {
  const [open, setOpen] = useState(false)
  return (
    <button
      onClick={() => setOpen(!open)}
      className="w-full text-left bg-white border border-hairline rounded-md p-4 hover:border-ink/20 transition-colors"
    >
      <div className="flex items-start justify-between gap-3">
        <p className="text-sm text-ink leading-relaxed">{q.question}</p>
        <ChevronDown
          size={16}
          className={`shrink-0 mt-0.5 text-ink-soft transition-transform ${open ? 'rotate-180' : ''}`}
        />
      </div>
      <div className="flex items-center gap-2 mt-2">
        <span className={`text-[11px] font-mono ${DIFFICULTY_TONE[q.difficulty] || 'text-ink-soft'}`}>
          {q.difficulty}
        </span>
        {q.topic && <span className="text-[11px] font-mono text-ink-soft">· {q.topic}</span>}
      </div>
    </button>
  )
}

export default function InterviewPrep() {
  const { targetRole, userSkills, activeResume } = useCareer()
  const [difficulty, setDifficulty] = useState('')
  const [questions, setQuestions] = useState(null)
  const [activeTab, setActiveTab] = useState('technical')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  const handleGenerate = async () => {
    if (!targetRole) return
    setIsLoading(true)
    setError('')
    try {
      const result = await coachService.generateInterviewQuestions({
        targetRole,
        userSkills,
        resumeData: activeResume?.parsedData || null,
        difficulty: difficulty || null,
      })
      setQuestions(result)
    } catch (err) {
      setError(getApiErrorMessage(err))
    } finally {
      setIsLoading(false)
    }
  }

  if (!targetRole) {
    return (
      <DashboardLayout title="Interview prep" subtitle="Personalized questions for your target role.">
        <Card>
          <p className="text-sm text-ink-soft">Set your target role on the Dashboard first.</p>
        </Card>
      </DashboardLayout>
    )
  }

  return (
    <DashboardLayout title="Interview prep" subtitle={`Practice for your ${targetRole} interview.`}>
      <Card className="mb-6">
        <div className="flex flex-wrap items-end gap-3">
          <div>
            <label className="block text-xs font-medium text-ink-soft uppercase tracking-wide mb-1.5">
              Difficulty
            </label>
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="border border-hairline rounded-md px-3 py-2 text-sm bg-white focus:border-route/60 outline-none"
            >
              <option value="">All levels</option>
              <option value="Beginner">Beginner</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>
          </div>
          <Button variant="accent" onClick={handleGenerate} disabled={isLoading}>
            {isLoading ? 'Generating…' : 'Generate questions'}
          </Button>
        </div>
        {error && <p className="text-sm text-red-600 mt-3">{error}</p>}
      </Card>

      {questions && (
        <div>
          <div className="flex gap-1 mb-4 border-b border-hairline">
            {TABS.map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-4 py-2.5 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab
                    ? 'border-route text-ink'
                    : 'border-transparent text-ink-soft hover:text-ink'
                }`}
              >
                {TAB_LABELS[tab]}{' '}
                <span className="text-ink-soft/60 font-mono text-xs">({questions[tab].length})</span>
              </button>
            ))}
          </div>

          <div className="space-y-2.5">
            {questions[activeTab].map((q, i) => (
              <QuestionCard key={i} q={q} />
            ))}
            {questions[activeTab].length === 0 && (
              <p className="text-sm text-ink-soft">No questions at this difficulty level.</p>
            )}
          </div>
        </div>
      )}
    </DashboardLayout>
  )
}
