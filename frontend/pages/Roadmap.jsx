import { useEffect, useState } from 'react'
import { CheckCircle2, Circle, CircleDot } from 'lucide-react'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import { useCareer } from '../contexts/CareerContext'
import * as roadmapService from '../services/roadmapService'

const STATUS_CYCLE = ['Not Started', 'In Progress', 'Completed']

const LEVEL_META = {
  Beginner: { color: '#7C9885', dim: '#E4ECE6' },
  Intermediate: { color: '#E0A526', dim: '#FBF1DC' },
  Advanced: { color: '#FF6B35', dim: '#FFE9E0' },
}

function StatusIcon({ status }) {
  if (status === 'Completed') return <CheckCircle2 size={18} className="text-sage" />
  if (status === 'In Progress') return <CircleDot size={18} className="text-amber" />
  return <Circle size={18} className="text-ink-soft/40" />
}

export default function Roadmap() {
  const { targetRole, userSkills, activeRoadmapId } = useCareer()
  const [roadmap, setRoadmap] = useState(null)
  const [progressMap, setProgressMap] = useState({}) // skill_name -> status
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!targetRole || userSkills.length === 0) return
    setIsLoading(true)
    setError('')
    roadmapService
      .generateRoadmapPreview(userSkills, targetRole)
      .then(setRoadmap)
      .catch((err) => setError(err?.response?.data?.detail || 'Could not generate roadmap.'))
      .finally(() => setIsLoading(false))
  }, [targetRole, userSkills])

  useEffect(() => {
    if (!activeRoadmapId) return
    roadmapService.getRoadmapProgress(activeRoadmapId).then((data) => {
      const map = {}
      data.progress.forEach((p) => {
        map[p.skill_name] = p.status
      })
      setProgressMap(map)
    })
  }, [activeRoadmapId])

  const cycleStatus = async (skillName) => {
    const current = progressMap[skillName] || 'Not Started'
    const next = STATUS_CYCLE[(STATUS_CYCLE.indexOf(current) + 1) % STATUS_CYCLE.length]
    setProgressMap((m) => ({ ...m, [skillName]: next }))

    if (activeRoadmapId) {
      try {
        await roadmapService.updateSkillProgress(activeRoadmapId, skillName, next)
      } catch {
        // revert on failure
        setProgressMap((m) => ({ ...m, [skillName]: current }))
      }
    }
  }

  if (!targetRole || userSkills.length === 0) {
    return (
      <DashboardLayout title="Roadmap" subtitle="Your personalized learning path.">
        <Card>
          <p className="text-sm text-ink-soft">
            Set your target role and current skills on the Dashboard first to generate a roadmap.
          </p>
        </Card>
      </DashboardLayout>
    )
  }

  const levels = roadmap
    ? [
        { name: 'Beginner', data: roadmap.beginner },
        { name: 'Intermediate', data: roadmap.intermediate },
        { name: 'Advanced', data: roadmap.advanced },
      ]
    : []

  return (
    <DashboardLayout
      title="Your roadmap"
      subtitle={`The route to becoming a ${targetRole}${
        roadmap ? ` — about ${roadmap.total_estimated_weeks} weeks` : ''
      }`}
    >
      {isLoading && <p className="text-sm text-ink-soft">Charting your route…</p>}
      {error && <p className="text-sm text-red-600">{error}</p>}

      {roadmap && (
        <div className="relative">
          {/* The trail: a vertical dashed route line connecting each level node */}
          <div
            className="absolute left-[27px] top-3 bottom-3 w-0 border-l-2 border-dashed"
            style={{ borderColor: '#E8E2D4' }}
            aria-hidden="true"
          />

          <div className="space-y-8">
            {levels.map(({ name, data }) => (
              <div key={name} className="relative flex gap-6">
                <div className="relative z-10 shrink-0 flex flex-col items-center pt-1">
                  <div
                    className="w-14 h-14 rounded-full flex items-center justify-center font-display font-semibold text-sm border-2"
                    style={{
                      backgroundColor: LEVEL_META[name].dim,
                      borderColor: LEVEL_META[name].color,
                      color: LEVEL_META[name].color,
                    }}
                  >
                    {data.estimated_weeks}w
                  </div>
                </div>

                <Card className="flex-1">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="font-display font-semibold text-ink">{name}</h3>
                    <span className="text-xs font-mono text-ink-soft">
                      {data.skills.length} skill{data.skills.length === 1 ? '' : 's'}
                    </span>
                  </div>

                  {data.skills.length === 0 ? (
                    <p className="text-sm text-ink-soft">Nothing here — you're covered at this level.</p>
                  ) : (
                    <ul className="space-y-1.5">
                      {data.skills.map((skill) => {
                        const status = progressMap[skill] || 'Not Started'
                        return (
                          <li key={skill}>
                            <button
                              onClick={() => cycleStatus(skill)}
                              className="w-full flex items-center gap-3 px-2.5 py-2 rounded hover:bg-paper-dim transition-colors text-left group"
                            >
                              <StatusIcon status={status} />
                              <span
                                className={`font-mono text-sm flex-1 ${
                                  status === 'Completed' ? 'text-ink-soft line-through' : 'text-ink'
                                }`}
                              >
                                {skill}
                              </span>
                              <span className="text-[11px] text-ink-soft/0 group-hover:text-ink-soft/70 transition-colors">
                                {status}
                              </span>
                            </button>
                          </li>
                        )
                      })}
                    </ul>
                  )}
                </Card>
              </div>
            ))}
          </div>
        </div>
      )}
    </DashboardLayout>
  )
}
