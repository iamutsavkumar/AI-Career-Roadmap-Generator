import { useState, useRef } from 'react'
import { Upload, FileText, Loader2 } from 'lucide-react'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import Button from '../components/Button'
import ScoreBreakdownChart from '../components/charts/ScoreBreakdownChart'
import PercentageGauge from '../components/charts/PercentageGauge'
import { useCareer } from '../contexts/CareerContext'
import { getApiErrorMessage } from '../services/api'
import * as resumeService from '../services/resumeService'

export default function ResumeAnalysis() {
  const { targetRole, activeResume, setActiveResume } = useCareer()
  const fileInputRef = useRef(null)

  const [isUploading, setIsUploading] = useState(false)
  const [parsedData, setParsedData] = useState(activeResume?.parsedData || null)
  const [score, setScore] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [jobMatch, setJobMatch] = useState(null)
  const [isMatching, setIsMatching] = useState(false)
  const [error, setError] = useState('')

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    setError('')
    setIsUploading(true)
    setParsedData(null)
    setScore(null)
    try {
      const uploaded = await resumeService.uploadResume(file)
      const parsed = await resumeService.parseResume(uploaded.resume_id)
      setParsedData(parsed.parsed_data)
      setActiveResume({ resumeId: uploaded.resume_id, parsedData: parsed.parsed_data })

      const scoreResult = await resumeService.scoreResume(uploaded.resume_id, targetRole || null)
      setScore(scoreResult)
    } catch (err) {
      setError(getApiErrorMessage(err))
    } finally {
      setIsUploading(false)
    }
  }

  const handleMatchJob = async () => {
    if (!parsedData || !jobDescription.trim()) return
    setIsMatching(true)
    setError('')
    try {
      const result = await resumeService.matchJobDescription(parsedData, jobDescription)
      setJobMatch(result)
    } catch (err) {
      setError(getApiErrorMessage(err))
    } finally {
      setIsMatching(false)
    }
  }

  return (
    <DashboardLayout title="Resume analysis" subtitle="Upload your resume to get an explainable score.">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf"
            className="hidden"
            onChange={handleFileChange}
          />

          {!parsedData && !isUploading && (
            <button
              onClick={() => fileInputRef.current?.click()}
              className="w-full border-2 border-dashed border-hairline rounded-md py-12 flex flex-col items-center gap-3 hover:border-route/50 hover:bg-paper-dim/50 transition-colors"
            >
              <Upload className="text-ink-soft" size={28} />
              <div className="text-center">
                <p className="text-sm font-medium text-ink">Upload your resume</p>
                <p className="text-xs text-ink-soft mt-1">PDF only, up to 10MB</p>
              </div>
            </button>
          )}

          {isUploading && (
            <div className="py-12 flex flex-col items-center gap-3">
              <Loader2 className="animate-spin text-route" size={28} />
              <p className="text-sm text-ink-soft">Reading and scoring your resume…</p>
            </div>
          )}

          {error && (
            <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded px-3 py-2 mt-3">
              {error}
            </p>
          )}

          {parsedData && (
            <div className="space-y-5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <FileText size={18} className="text-route" />
                  <span className="font-medium text-ink">{parsedData.name || 'Parsed resume'}</span>
                </div>
                <Button variant="ghost" size="sm" onClick={() => fileInputRef.current?.click()}>
                  Upload another
                </Button>
              </div>

              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-ink-soft text-xs uppercase tracking-wide mb-1">Email</p>
                  <p className="text-ink">{parsedData.email || '—'}</p>
                </div>
                <div>
                  <p className="text-ink-soft text-xs uppercase tracking-wide mb-1">Phone</p>
                  <p className="text-ink">{parsedData.phone || '—'}</p>
                </div>
              </div>

              <div>
                <p className="text-ink-soft text-xs uppercase tracking-wide mb-2">Detected skills</p>
                <div className="flex flex-wrap gap-1.5">
                  {parsedData.skills.map((skill) => (
                    <span
                      key={skill}
                      className="font-mono text-xs bg-paper-dim border border-hairline text-ink-soft rounded-sm px-2 py-1"
                    >
                      {skill}
                    </span>
                  ))}
                  {parsedData.skills.length === 0 && (
                    <p className="text-sm text-ink-soft">No skills detected.</p>
                  )}
                </div>
              </div>
            </div>
          )}
        </Card>

        <Card className="flex flex-col items-center justify-center">
          {score ? (
            <PercentageGauge value={score.overall_score} label="Resume score" />
          ) : (
            <p className="text-sm text-ink-soft text-center py-6">
              Your overall score will appear here after upload.
            </p>
          )}
        </Card>
      </div>

      {score && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
          <Card>
            <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-4">
              Score breakdown
            </h2>
            <ScoreBreakdownChart breakdown={score.breakdown} />
          </Card>

          <Card>
            <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-3">
              Strengths &amp; recommendations
            </h2>
            {score.strengths.length > 0 && (
              <div className="mb-4">
                <p className="text-xs text-ink-soft mb-1.5">Strong areas</p>
                <div className="flex flex-wrap gap-1.5">
                  {score.strengths.map((s) => (
                    <span
                      key={s}
                      className="text-xs font-mono bg-sage-dim text-sage border border-sage/30 rounded-sm px-2 py-1"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}
            <ul className="space-y-2">
              {score.recommendations.map((rec, i) => (
                <li key={i} className="text-sm text-ink-soft flex gap-2">
                  <span className="text-route shrink-0">→</span>
                  {rec}
                </li>
              ))}
            </ul>
          </Card>
        </div>
      )}

      {parsedData && (
        <Card className="mt-6">
          <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-3">
            Match against a job description
          </h2>
          <textarea
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Paste a job description here…"
            rows={5}
            className="w-full border border-hairline rounded-md px-3.5 py-2.5 text-sm bg-white focus:border-route/60 outline-none resize-none"
          />
          <Button
            variant="accent"
            size="sm"
            className="mt-3"
            onClick={handleMatchJob}
            disabled={!jobDescription.trim() || isMatching}
          >
            {isMatching ? 'Comparing…' : 'Compare to my resume'}
          </Button>

          {jobMatch && (
            <div className="mt-5 grid grid-cols-1 md:grid-cols-3 gap-5">
              <div className="flex flex-col items-center">
                <PercentageGauge value={jobMatch.match_percentage} label="Match" size={120} color="#7C9885" />
              </div>
              <div>
                <p className="text-xs text-ink-soft uppercase tracking-wide mb-1.5">Matched</p>
                <div className="flex flex-wrap gap-1.5">
                  {jobMatch.matched_keywords.map((k) => (
                    <span key={k} className="text-xs font-mono bg-sage-dim text-sage border border-sage/30 rounded-sm px-2 py-1">
                      {k}
                    </span>
                  ))}
                </div>
              </div>
              <div>
                <p className="text-xs text-ink-soft uppercase tracking-wide mb-1.5">Missing</p>
                <div className="flex flex-wrap gap-1.5">
                  {jobMatch.missing_keywords.map((k) => (
                    <span key={k} className="text-xs font-mono bg-route/10 text-route-dark border border-route/30 rounded-sm px-2 py-1">
                      {k}
                    </span>
                  ))}
                </div>
              </div>
              <div className="md:col-span-3 pt-3 border-t border-hairline">
                <ul className="space-y-1.5">
                  {jobMatch.suggestions.map((s, i) => (
                    <li key={i} className="text-sm text-ink-soft flex gap-2">
                      <span className="text-route shrink-0">→</span>
                      {s}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </Card>
      )}
    </DashboardLayout>
  )
}
