import { useEffect, useState } from 'react'
import { Users, FileText, Map, MessageSquare } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts'
import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import api from '../services/api'

function StatCard({ icon: Icon, label, value, sublabel }) {
  return (
    <Card className="flex items-start gap-3">
      <div className="w-9 h-9 rounded-md bg-route/10 flex items-center justify-center shrink-0">
        <Icon size={17} className="text-route-dark" />
      </div>
      <div>
        <p className="text-2xl font-display font-semibold text-ink leading-tight">{value}</p>
        <p className="text-xs text-ink-soft mt-0.5">{label}</p>
        {sublabel && <p className="text-[11px] text-sage mt-0.5">{sublabel}</p>}
      </div>
    </Card>
  )
}

export default function Admin() {
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api
      .get('/api/admin/stats')
      .then(({ data }) => setStats(data))
      .catch((err) => setError(err?.response?.data?.detail || 'Could not load admin stats.'))
  }, [])

  return (
    <DashboardLayout title="Admin" subtitle="Platform-wide usage analytics.">
      {error && <p className="text-sm text-red-600">{error}</p>}

      {stats && (
        <>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <StatCard
              icon={Users}
              label="Total users"
              value={stats.total_users}
              sublabel={`+${stats.new_users_last_7_days} this week`}
            />
            <StatCard
              icon={FileText}
              label="Resumes uploaded"
              value={stats.total_resumes}
              sublabel={`+${stats.resumes_uploaded_last_7_days} this week`}
            />
            <StatCard icon={Map} label="Roadmaps generated" value={stats.total_roadmaps} />
            <StatCard icon={MessageSquare} label="Chat messages" value={stats.total_chat_messages} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-4">
                Popular target roles
              </h2>
              {stats.popular_target_roles.length > 0 ? (
                <BarChart
                  width={480}
                  height={Math.max(200, stats.popular_target_roles.length * 36)}
                  data={stats.popular_target_roles}
                  layout="vertical"
                  margin={{ left: 8, right: 16 }}
                >
                  <CartesianGrid horizontal={false} stroke="#E8E2D4" />
                  <XAxis type="number" tick={{ fontSize: 11, fill: '#3D4759' }} axisLine={{ stroke: '#E8E2D4' }} />
                  <YAxis
                    type="category"
                    dataKey="target_role"
                    width={150}
                    tick={{ fontSize: 11, fill: '#1B2430' }}
                    axisLine={{ stroke: '#E8E2D4' }}
                  />
                  <Tooltip contentStyle={{ borderRadius: 4, borderColor: '#E8E2D4', fontSize: 12 }} />
                  <Bar dataKey="count" fill="#FF6B35" radius={[0, 3, 3, 0]} barSize={16} />
                </BarChart>
              ) : (
                <p className="text-sm text-ink-soft">No roadmap data yet.</p>
              )}
            </Card>

            <Card>
              <h2 className="text-sm font-semibold text-ink uppercase tracking-wide mb-4">
                Resume scoring
              </h2>
              <div className="flex items-center gap-4">
                <span className="text-4xl font-display font-semibold text-route-dark">
                  {stats.average_resume_score}
                </span>
                <p className="text-sm text-ink-soft">Average overall score across all scored resumes.</p>
              </div>
              <div className="mt-6 pt-4 border-t border-hairline">
                <p className="text-xs text-ink-soft">Active users</p>
                <p className="text-lg font-medium text-ink">
                  {stats.active_users} / {stats.total_users}
                </p>
              </div>
            </Card>
          </div>
        </>
      )}
    </DashboardLayout>
  )
}
