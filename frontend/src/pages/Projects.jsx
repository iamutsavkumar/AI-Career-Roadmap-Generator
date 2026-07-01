import { useEffect, useState } from 'react'
import { Clock, Layers } from 'lucide-react'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import { useCareer } from '../contexts/CareerContext'
import * as roadmapService from '../services/roadmapService'

const DIFFICULTY_TONE = {
  Beginner: 'text-sage bg-sage-dim border-sage/40',
  Intermediate: 'text-amber bg-amber/10 border-amber/30',
  Advanced: 'text-route-dark bg-route/10 border-route/30',
}

export default function Projects() {
  const { targetRole, userSkills } = useCareer()
  const [data, setData] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!targetRole || userSkills.length === 0) return
    setIsLoading(true)
    setError('')
    roadmapService
      .recommendProjects(userSkills, targetRole, 9)
      .then(setData)
      .catch((err) => setError(err?.response?.data?.detail || 'Could not load projects.'))
      .finally(() => setIsLoading(false))
  }, [targetRole, userSkills])

  if (!targetRole || userSkills.length === 0) {
    return (
      <DashboardLayout title="Recommended projects" subtitle="Hands-on practice for your skill gaps.">
        <Card>
          <p className="text-sm text-ink-soft">
            Set your target role and current skills on the Dashboard first.
          </p>
        </Card>
      </DashboardLayout>
    )
  }

  return (
    <DashboardLayout
      title="Recommended projects"
      subtitle={`Build these to practice the skills ${targetRole} roles expect.`}
    >
      {isLoading && <p className="text-sm text-ink-soft">Finding projects for you…</p>}
      {error && <p className="text-sm text-red-600">{error}</p>}

      {data && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {data.recommended_projects.map((project) => (
            <Card key={project.title} className="flex flex-col">
              <div className="flex items-start justify-between gap-2 mb-2">
                <h3 className="font-display font-semibold text-ink leading-snug">{project.title}</h3>
              </div>

              <span
                className={`self-start text-[11px] font-mono border rounded-sm px-2 py-0.5 mb-3 ${
                  DIFFICULTY_TONE[project.difficulty] || DIFFICULTY_TONE.Intermediate
                }`}
              >
                {project.difficulty}
              </span>

              <div className="flex items-center gap-1.5 text-xs text-ink-soft mb-3">
                <Clock size={13} />
                <span>{project.estimated_weeks} week{project.estimated_weeks === 1 ? '' : 's'}</span>
                <span className="mx-1">·</span>
                <Layers size={13} />
                <span>Targets {project.addresses_missing_skill}</span>
              </div>

              <div className="flex flex-wrap gap-1.5 mt-auto pt-3 border-t border-hairline">
                {project.skills_gained.map((skill) => (
                  <span
                    key={skill}
                    className="font-mono text-[11px] bg-paper-dim text-ink-soft border border-hairline rounded-sm px-1.5 py-0.5"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </Card>
          ))}

          {data.recommended_projects.length === 0 && (
            <p className="text-sm text-sage col-span-full">
              No project gaps found — you already cover the skills for this role.
            </p>
          )}
        </div>
      )}
    </DashboardLayout>
  )
}
