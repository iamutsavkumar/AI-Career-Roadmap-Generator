export default function SkillChip({ children, tone = 'neutral', size = 'md' }) {
  const tones = {
    neutral: 'bg-paper-dim text-ink-soft border-hairline',
    route: 'bg-route/10 text-route-dark border-route/30',
    sage: 'bg-sage-dim text-sage border-sage/40',
    amber: 'bg-amber/10 text-amber border-amber/30',
  }

  const sizes = {
    sm: 'text-[11px] px-2 py-0.5',
    md: 'text-xs px-2.5 py-1',
  }

  return (
    <span
      className={`inline-flex items-center gap-1 font-mono border rounded-sm ${tones[tone]} ${sizes[size]}`}
    >
      {children}
    </span>
  )
}
