import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Cell } from 'recharts'

const colorByScore = (score) => {
  if (score >= 75) return '#7C9885'
  if (score >= 50) return '#E0A526'
  return '#FF6B35'
}

export default function ScoreBreakdownChart({ breakdown }) {
  const data = breakdown.map((item) => ({ name: item.label, score: item.score }))

  return (
    <BarChart
      width={520}
      height={Math.max(220, data.length * 42)}
      data={data}
      layout="vertical"
      margin={{ top: 8, right: 24, bottom: 8, left: 8 }}
    >
      <CartesianGrid horizontal={false} stroke="#E8E2D4" />
      <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11, fill: '#3D4759' }} axisLine={{ stroke: '#E8E2D4' }} />
      <YAxis
        type="category"
        dataKey="name"
        width={110}
        tick={{ fontSize: 12, fill: '#1B2430', fontFamily: 'Inter' }}
        axisLine={{ stroke: '#E8E2D4' }}
      />
      <Tooltip
        cursor={{ fill: '#F2EDE1' }}
        contentStyle={{ borderRadius: 4, borderColor: '#E8E2D4', fontSize: 12 }}
        formatter={(value) => [`${value}`, 'Score']}
      />
      <Bar dataKey="score" radius={[0, 3, 3, 0]} barSize={18}>
        {data.map((entry, index) => (
          <Cell key={index} fill={colorByScore(entry.score)} />
        ))}
      </Bar>
    </BarChart>
  )
}
