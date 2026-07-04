import Sidebar from "../components/Sidebar";

export default function DashboardLayout({ children, title, subtitle, actions }) {
  return (
    <div className="flex min-h-screen bg-paper">
      <Sidebar />
      <main className="flex-1 min-w-0">
        <div className="max-w-6xl mx-auto px-6 md:px-10 py-8">
          {(title || actions) && (
            <div className="flex items-start justify-between gap-4 mb-8">
              <div>
                {title && (
                  <h1 className="text-2xl font-semibold text-ink tracking-tight">{title}</h1>
                )}
                {subtitle && <p className="mt-1 text-sm text-ink-soft">{subtitle}</p>}
              </div>
              {actions && <div className="shrink-0">{actions}</div>}
            </div>
          )}
          {children}
        </div>
      </main>
    </div>
  )
}
