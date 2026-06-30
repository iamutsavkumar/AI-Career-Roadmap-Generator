import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Map,
  FolderGit2,
  Award,
  FileSearch,
  MessageCircleQuestion,
  Bot,
  UserCircle,
  ShieldCheck,
  LogOut,
} from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/roadmap', label: 'Roadmap', icon: Map },
  { to: '/projects', label: 'Projects', icon: FolderGit2 },
  { to: '/certifications', label: 'Certifications', icon: Award },
  { to: '/resume', label: 'Resume Analysis', icon: FileSearch },
  { to: '/interview-prep', label: 'Interview Prep', icon: MessageCircleQuestion },
  { to: '/coach', label: 'Career Coach', icon: Bot },
  { to: '/profile', label: 'Profile', icon: UserCircle },
]

export default function Sidebar() {
  const { user, logout } = useAuth()

  return (
    <aside className="w-60 shrink-0 h-screen sticky top-0 flex flex-col bg-paper border-r border-hairline">
      {/* Signature mark: a waypoint route -- dotted trail line connecting nodes */}
      <div className="px-5 pt-6 pb-5">
        <div className="flex items-center gap-2.5">
          <svg width="28" height="20" viewBox="0 0 28 20" fill="none" aria-hidden="true">
            <path
              d="M2 17C7 17 7 3 13 3C19 3 19 17 26 17"
              stroke="#FF6B35"
              strokeWidth="2"
              strokeLinecap="round"
              strokeDasharray="1 4.2"
            />
            <circle cx="2" cy="17" r="2" fill="#1B2430" />
            <circle cx="13" cy="3" r="2" fill="#FF6B35" />
            <circle cx="26" cy="17" r="2" fill="#7C9885" />
          </svg>
          <span className="font-display font-semibold text-lg tracking-tight text-ink">
            Waypoint
          </span>
        </div>
        <p className="mt-1 text-[11px] font-mono text-ink-soft/70 uppercase tracking-wider">
          Career Roadmap
        </p>
      </div>

      <nav className="flex-1 px-3 space-y-0.5 overflow-y-auto">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded text-sm transition-colors ${
                isActive
                  ? 'bg-ink text-paper font-medium'
                  : 'text-ink-soft hover:bg-paper-dim hover:text-ink'
              }`
            }
          >
            <Icon size={17} strokeWidth={2} />
            {label}
          </NavLink>
        ))}

        {user?.is_admin && (
          <NavLink
            to="/admin"
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded text-sm transition-colors ${
                isActive
                  ? 'bg-ink text-paper font-medium'
                  : 'text-ink-soft hover:bg-paper-dim hover:text-ink'
              }`
            }
          >
            <ShieldCheck size={17} strokeWidth={2} />
            Admin
          </NavLink>
        )}
      </nav>

      <div className="px-3 py-4 border-t border-hairline">
        <div className="px-3 pb-2">
          <p className="text-sm font-medium text-ink truncate">{user?.full_name}</p>
          <p className="text-xs text-ink-soft truncate">{user?.email}</p>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-3 px-3 py-2 rounded text-sm text-ink-soft hover:bg-paper-dim hover:text-ink transition-colors"
        >
          <LogOut size={16} />
          Sign out
        </button>
      </div>
    </aside>
  )
}
