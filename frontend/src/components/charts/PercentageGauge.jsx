import { RadialBarChart, RadialBar, PolarAngleAxis } from 'recharts'

/**
 * Circular gauge showing a 0-100 percentage (skill match %, resume score, etc).
 * The percentage is overlaid on the chart via absolute positioning (not a
 * negative margin hack) so the label below it never gets clipped.
 */
export default function PercentageGauge({ value, label, size = 160, color = '#FF6B35' }) {
  // Floor the displayed arc slightly above 0 so very low (but non-zero)
  // percentages still render a visible sliver instead of looking empty/broken.
  const displayValue = value > 0 && value < 3 ? 3 : value
  const data = [{ value: displayValue, fill: color }]

  return (
    <div className="flex flex-col items-center" style={{ width: size }}>
      <div className="relative" style={{ width: size, height: size }}>
        <RadialBarChart
          width={size}
          height={size}
          innerRadius="70%"
          outerRadius="100%"
          data={data}
          startAngle={90}
          endAngle={-270}
        >
          <PolarAngleAxis type="number" domain={[0, 100]} angleAxisId={0} tick={false} />
          <RadialBar
            dataKey="value"
            background={{ fill: '#F2EDE1' }}
            cornerRadius={6}
            angleAxisId={0}
          />
        </RadialBarChart>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-3xl font-display font-semibold text-ink">{Math.round(value)}%</span>
        </div>
      </div>
      {label && (
        <p className="mt-3 text-xs font-mono text-ink-soft uppercase tracking-wide text-center">
          {label}
        </p>
      )}
    </div>
  )
}
