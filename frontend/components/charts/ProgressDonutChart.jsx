import { PieChart, Pie, Cell, Tooltip, Legend } from 'recharts'

const COLORS = {
  Completed: '#7C9885',
  'In Progress': '#E0A526',
  'Not Started': '#E8E2D4',
}

export default function ProgressDonutChart({ completed, inProgress, notStarted }) {
  const data = [
    { name: 'Completed', value: completed },
    { name: 'In Progress', value: inProgress },
    { name: 'Not Started', value: notStarted },
  ].filter((d) => d.value > 0)

  if (data.length === 0) {
    return <p className="text-sm text-ink-soft">No skills tracked yet.</p>
  }

  return (
    <PieChart width={280} height={220}>
      <Pie
        data={data}
        dataKey="value"
        nameKey="name"
        innerRadius={55}
        outerRadius={85}
        paddingAngle={2}
      >
        {data.map((entry) => (
          <Cell key={entry.name} fill={COLORS[entry.name]} stroke="none" />
        ))}
      </Pie>
      <Tooltip contentStyle={{ borderRadius: 4, borderColor: '#E8E2D4', fontSize: 12 }} />
      <Legend
        verticalAlign="bottom"
        height={36}
        formatter={(value) => <span style={{ fontSize: 12, color: '#3D4759' }}>{value}</span>}
      />
    </PieChart>
  )
}
