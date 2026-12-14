import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { BF_SERIES, CHARTS, SERIES, chartData } from './benchmarks'

const fmt = (v) => (v >= 100 ? Math.round(v).toLocaleString() : v >= 1 ? v.toFixed(2) : v.toPrecision(2))

// F7 main area: the selected benchmark chart, with log scales and exact values on hover.
export default function BenchmarksView({ state }) {
  const { data, chartId, family } = state
  if (!data) return <div className="graph-empty">Loading benchmark results…</div>
  const chart = CHARTS.find((c) => c.id === chartId)
  const fam = family ?? chart.family
  const rows = chartData(data.results, chart, fam)
  const series = chart.special === 'bf_order' ? BF_SERIES : SERIES

  return (
    <div className="chart-page">
      <h2>
        {chart.title}
        {chart.familySwitch ? `, ${fam} graphs` : ''}
      </h2>
      <ResponsiveContainer width="100%" height="85%">
        <LineChart data={rows} margin={{ top: 10, right: 30, left: 20, bottom: 30 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="x"
            type="number"
            scale="log"
            domain={['dataMin', 'dataMax']}
            tickFormatter={fmt}
            label={{ value: chart.xLabel, position: 'insideBottom', offset: -15 }}
            allowDataOverflow
          />
          <YAxis
            type="number"
            scale="log"
            domain={['auto', 'auto']}
            tickFormatter={fmt}
            label={{ value: chart.yLabel, angle: -90, position: 'insideLeft', offset: -5, style: { textAnchor: 'middle' } }}
            allowDataOverflow
          />
          <Tooltip formatter={(v, name) => [fmt(v), name]} labelFormatter={(x) => `${chart.xLabel}: ${fmt(x)}`} />
          <Legend verticalAlign="top" height={36} />
          {series.map((s) => (
            <Line key={s.key} dataKey={s.key} name={s.label} stroke={s.color} strokeWidth={2.5} dot={{ r: 4 }} connectNulls isAnimationActive={false} />
          ))}
        </LineChart>
      </ResponsiveContainer>
      <p className="muted small chart-foot">Log scales on both axes. Hover a point for exact values.</p>
    </div>
  )
}
