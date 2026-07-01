import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import Button from '../components/Button'
import SkillInput from '../components/SkillInput'
import PercentageGauge from '../components/charts/PercentageGauge'
import ProgressDonutChart from '../components/charts/ProgressDonutChart'
import { useCareer } from '../contexts/CareerContext'
import { useAuth } from '../contexts/AuthContext'
import { getApiErrorMessage } from '../services/api'
import * as roadmapService from '../services/roadmapService'

export default function Dashboard() {
  const { user } = useAuth()
  const { targetRole, userSkills, setTargetRole, setUserSkills, activeRoadmapId, setActiveRoadmapId } =
    useCareer()
  const navigate = useNavigate()

  const [roles, setRoles] = useState([])
  const [skillGap, setSkillGap] = useState(null)
  const [progress, setProgress] = useState(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    roadmapService.getCareerRoles().then((r) => setRoles(r.roles)).catch(() => {})
  }, [])

  useEffect(() => {
    if (activeRoadmapId) {
      roadmapService.getRoadmapProgress(activeRoadmapId).then(setProgress).catch(() => {})
    }
  }, [activeRoadmapId])

  const handleAnalyze = async () => {
    if (!targetRole || userSkills.length === 0) return
    setError('')
    setIsAnalyzing(true)
    try {
      const gap = await roadmapService.analyzeSkillGap(userSkills, targetRole)
      setSkillGap(gap)
      const saved = await roadmapService.saveRoadmap(targetRole, userSkills)
      setActiveRoadmapId(saved.id)
      const prog = await roadmapService.getRoadmapProgress(saved.id)
      setProgress(prog)
    } catch (err) {
      setError(getApiErrorMessage(err))
    } finally {
      setIsAnalyzing(false)
    }
  }

  return (
    <DashboardLayout
      title={`Welcome back, ${user?.full_name?.split(' ')[0] || 'there'}`}
      subtitle="Set your target role and current skills to chart your route."
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-4">
            Your starting point
          </h2>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-ink mb-1.5">Target role</label>
              <select
                value={targetRole}
                onChange={(e) => setTargetRole(e.target.value)}
                className="w-full border border-hairline rounded-md px-3.5 py-2.5 text-sm bg-white focus:border-route/60 outline-none"
              >
                <option value="">Select a role…</option>
                {roles.map((role) => (
                  <option key={role} value={role}>
                    {role}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-ink mb-1.5">Current skills</label>
              <SkillInput skills={userSkills} onChange={setUserSkills} />
            </div>

            {error && (
              <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2">
                {error}
              </p>
            )}

            <Button
              variant="accent"
              onClick={handleAnalyze}
              disabled={!targetRole || userSkills.length === 0 || isAnalyzing}
            >
              {isAnalyzing ? 'Charting your route…' : 'Analyze my skill gap'}
            </Button>
          </div>
        </Card>

        <Card className="flex flex-col items-center justify-center">
          {skillGap ? (
            <PercentageGauge value={skillGap.skill_match_percentage} label="Skill match" />
          ) : (
            <div className="text-center py-6">
              <p className="text-sm text-ink-soft">
                Your skill match will appear here once you analyze your gap.
              </p>
            </div>
          )}
        </Card>
      </div>

      {skillGap && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mt-6">
          <Card className="lg:col-span-2">
            <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-4">
              Missing skills for {targetRole}
            </h2>
            <div className="flex flex-wrap gap-2">
              {skillGap.missing_skills.map((skill) => (
                <span
                  key={skill}
                  className="font-mono text-xs bg-route/10 text-route-dark border border-route/30 rounded-sm px-2.5 py-1"
                >
                  {skill}
                </span>
              ))}
              {skillGap.missing_skills.length === 0 && (
                <p className="text-sm text-sage">You already cover every required skill 🎉</p>
              )}
            </div>

            <div className="mt-6 flex gap-3">
              <Button variant="secondary" size="sm" onClick={() => navigate('/roadmap')}>
                View full roadmap
              </Button>
              <Button variant="secondary" size="sm" onClick={() => navigate('/projects')}>
                See recommended projects
              </Button>
            </div>
          </Card>

          <Card className="flex flex-col items-center">
            <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-2 self-start">
              Roadmap progress
            </h2>
            {progress ? (
              <ProgressDonutChart
                completed={progress.completed_count}
                inProgress={progress.in_progress_count}
                notStarted={progress.not_started_count}
              />
            ) : (
              <p className="text-sm text-ink-soft py-8">No roadmap saved yet.</p>
            )}
          </Card>
        </div>
      )}
    </DashboardLayout>
  )
}
