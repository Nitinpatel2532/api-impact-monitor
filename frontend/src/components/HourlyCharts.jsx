import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { formatHour, formatMs } from '../format'

const BLUE = '#257de0'
const RED = '#dc3c3d'
const GRID = '#e7e7e7'
const BASELINE = '#c2c2c2'
const TEXT = '#666666'

const axisProps = { tick: { fill: TEXT, fontSize: 12 }, tickLine: false }
const xAxis = (
  <XAxis dataKey="hour" tickFormatter={formatHour} minTickGap={24} axisLine={{ stroke: BASELINE }} {...axisProps} />
)
const tooltipProps = {
  labelFormatter: (hour) => `From ${formatHour(hour)}`,
  itemStyle: { color: '#191919' },
  separator: ': ',
  isAnimationActive: false,
}

// A line needs two points. An hour with no neighbours is drawn as a dot, or it would be invisible.
function LonelyDot({ cx, cy, index, points }) {
  const hasValue = (point) => point?.value !== null && point?.value !== undefined
  if (!hasValue(points[index]) || hasValue(points[index - 1]) || hasValue(points[index + 1])) {
    return null
  }
  return <circle cx={cx} cy={cy} r={4} fill={BLUE} />
}

function ChartCard({ title, subtitle, columns, hourly, children }) {
  const rows = hourly.filter((item) => item.passed + item.failed > 0)
  return (
    <div className="col-lg-6">
      <section className="card h-100">
        <div className="card-body">
          <h2 className="h6 mb-0">{title}</h2>
          <p className="text-body-secondary small">{subtitle}</p>
          <ResponsiveContainer width="100%" height={240}>
            {children}
          </ResponsiveContainer>
          <details className="small mt-2">
            <summary>Show as table</summary>
            <table className="table table-sm mb-0">
              <thead>
                <tr>
                  <th>Hour</th>
                  {columns.map((column) => (
                    <th key={column.label}>{column.label}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((item) => (
                  <tr key={item.hour}>
                    <td>{formatHour(item.hour)}</td>
                    {columns.map((column) => (
                      <td key={column.label}>{column.getText(item)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </div>
      </section>
    </div>
  )
}

// "hourly" comes from /analytics/summary/, one item per hour.
export default function HourlyCharts({ hourly }) {
  return (
    <div className="row g-3 mb-4">
      <ChartCard
        title="Average response time"
        subtitle="Milliseconds, per hour, last 24 hours"
        hourly={hourly}
        columns={[
          { label: 'Average', getText: (item) => formatMs(item.average_response_time_ms) },
        ]}
      >
        <LineChart data={hourly} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke={GRID} />
          {xAxis}
          <YAxis width={48} axisLine={false} allowDecimals={false} {...axisProps} />
          <Tooltip {...tooltipProps} formatter={formatMs} />
          <Line
            name="Average"
            dataKey="average_response_time_ms"
            type="linear"
            stroke={BLUE}
            strokeWidth={2}
            dot={LonelyDot}
            activeDot={{ r: 5 }}
            isAnimationActive={false}
          />
        </LineChart>
      </ChartCard>

      <ChartCard
        title="Checks"
        subtitle="Passed and failed, per hour, last 24 hours"
        hourly={hourly}
        columns={[
          { label: 'Passed', getText: (item) => item.passed },
          { label: 'Failed', getText: (item) => item.failed },
        ]}
      >
        <BarChart data={hourly} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke={GRID} />
          {xAxis}
          <YAxis width={48} axisLine={false} allowDecimals={false} {...axisProps} />
          <Tooltip {...tooltipProps} cursor={{ fill: '#f2f2f2' }} />
          <Legend formatter={(name) => <span style={{ color: TEXT }}>{name}</span>} />
          <Bar name="Passed" dataKey="passed" stackId="checks" fill={BLUE} maxBarSize={24} isAnimationActive={false} />
          <Bar name="Failed" dataKey="failed" stackId="checks" fill={RED} maxBarSize={24} isAnimationActive={false} />
        </BarChart>
      </ChartCard>
    </div>
  )
}
