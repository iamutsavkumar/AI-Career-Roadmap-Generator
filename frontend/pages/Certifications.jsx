import { useEffect, useState } from 'react'
import { ExternalLink } from 'lucide-react'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import { useCareer } from '../contexts/CareerContext'
import * as roadmapService from '../services/roadmapService'

export default function Certifications() {
  const { targetRole, userSkills } = useCareer()
  const [data, setData] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!targetRole) return
    setIsLoading(true)
    setError('')
    roadmapService
      .recommendCertifications(userSkills, targetRole)
      .then(setData)
      .catch((err) => setError(err?.response?.data?.detail || 'Could not load certifications.'))
      .finally(() => setIsLoading(false))
  }, [targetRole, userSkills])

  if (!targetRole) {
    return (
      <DashboardLayout title="Certifications" subtitle="Ranked by relevance to your skill gap.">
        <Card>
          <p className="text-sm text-ink-soft">Set your target role on the Dashboard first.</p>
        </Card>
      </DashboardLayout>
    )
  }

  return (
    <DashboardLayout
      title="Certifications"
      subtitle={`Ranked by how well they close your gap toward ${targetRole}.`}
    >
      {isLoading && <p className="text-sm text-ink-soft">Ranking certifications…</p>}
      {error && <p className="text-sm text-red-600">{error}</p>}

      {data && (
        <div className="space-y-3">
          {data.recommended_certifications.map((cert, idx) => (
            <Card key={cert.name} className="flex items-center gap-4">
              <span className="font-mono text-xs text-ink-soft/60 w-6 shrink-0">
                {String(idx + 1).padStart(2, '0')}
              </span>

              <div className="flex-1">
                <div className="flex items-center gap-2 flex-wrap">
                  <h3 className="font-medium text-ink">{cert.name}</h3>
                  <span className="text-[11px] font-mono text-ink-soft bg-paper-dim border border-hairline rounded-sm px-1.5 py-0.5">
                    {cert.provider}
                  </span>
                  <span className="text-[11px] font-mono text-sage bg-sage-dim border border-sage/30 rounded-sm px-1.5 py-0.5">
                    {cert.level}
                  </span>
                </div>
                <div className="flex flex-wrap gap-1 mt-1.5">
                  {cert.relevant_skills.map((skill) => (
                    <span key={skill} className="text-[11px] text-ink-soft">
                      {skill}
                      {cert.relevant_skills[cert.relevant_skills.length - 1] !== skill && ','}
                    </span>
                  ))}
                </div>
              </div>

              <div className="text-right shrink-0">
                <div className="text-sm font-display font-semibold text-route-dark mb-1">
                  {Math.round(cert.relevance_score * 100)}%
                </div>
                <a
                  href={cert.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-xs text-ink-soft hover:text-route-dark transition-colors"
                >
                  View <ExternalLink size={12} />
                </a>
              </div>
            </Card>
          ))}
        </div>
      )}
    </DashboardLayout>
  )
}
