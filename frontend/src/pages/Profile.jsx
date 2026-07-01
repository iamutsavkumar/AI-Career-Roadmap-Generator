import DashboardLayout from '../components/DashboardLayout'
import Card from '../components/Card'
import { useAuth } from '../contexts/AuthContext'

export default function Profile() {
  const { user } = useAuth()

  return (
    <DashboardLayout title="Profile" subtitle="Your account details.">
      <Card className="max-w-md">
        <div className="space-y-4">
          <div>
            <p className="text-xs text-ink-soft uppercase tracking-wide mb-1">Full name</p>
            <p className="text-sm text-ink">{user?.full_name}</p>
          </div>
          <div>
            <p className="text-xs text-ink-soft uppercase tracking-wide mb-1">Email</p>
            <p className="text-sm text-ink">{user?.email}</p>
          </div>
          <div>
            <p className="text-xs text-ink-soft uppercase tracking-wide mb-1">Account type</p>
            <p className="text-sm text-ink">{user?.is_admin ? 'Administrator' : 'Member'}</p>
          </div>
          <div>
            <p className="text-xs text-ink-soft uppercase tracking-wide mb-1">Member since</p>
            <p className="text-sm text-ink">
              {user?.created_at ? new Date(user.created_at).toLocaleDateString() : '—'}
            </p>
          </div>
        </div>
      </Card>
    </DashboardLayout>
  )
}
