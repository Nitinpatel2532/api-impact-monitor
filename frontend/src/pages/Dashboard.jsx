import { lazy, Suspense } from 'react'
import { Link } from 'react-router-dom'
import { Empty, ErrorAlert, Loading } from '../components/PageStates'
import StatTile from '../components/StatTile'
import { formatChangeType, formatDateTime, formatMs, formatPercent } from '../format'
import { useApi } from '../hooks/useApi'

// Recharts is big, so it is downloaded only when a page shows charts.
const HourlyCharts = lazy(() => import('../components/HourlyCharts'))

export default function Dashboard() {
  const { data, error, isLoading, reload } = useApi('/analytics/summary/', { refreshSeconds: 30 })

  return (
    <>
      <h1 className="h3 mb-4">Dashboard</h1>
      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {data?.total_endpoints === 0 && (
        <div className="card">
          <Empty title="Nothing to show yet">
            <p>Add an API, and its numbers appear here after the first check.</p>
            <Link className="btn btn-primary" to="/endpoints/new">
              Add endpoint
            </Link>
          </Empty>
        </div>
      )}
      {data?.total_endpoints > 0 && (
        <>
          <div className="row g-3 mb-3">
            <StatTile label="Endpoints" value={data.total_endpoints} />
            <StatTile label="Down now" value={data.down_endpoints} isBad={data.down_endpoints > 0} />
            <StatTile label="Uptime, last 24 hours" value={formatPercent(data.uptime_percent)} />
            <StatTile label="Average response time" value={formatMs(data.average_response_time_ms)} />
          </div>
          <Suspense fallback={<Loading />}>
            <HourlyCharts hourly={data.hourly} />
          </Suspense>
          <RecentBreakingChanges changes={data.recent_breaking_changes} />
        </>
      )}
    </>
  )
}

function RecentBreakingChanges({ changes }) {
  return (
    <section className="card">
      <div className="card-body">
        <div className="d-flex justify-content-between align-items-baseline mb-3">
          <h2 className="h5 mb-0">Recent breaking changes</h2>
          <Link to="/changes">All changes</Link>
        </div>
        {changes.length === 0 && <Empty title="No breaking changes found" />}
        <ul className="list-group list-group-flush">
          {changes.map((change) => (
            <li className="list-group-item px-0" key={change.id}>
              <div className="text-break">
                <code>{change.field_path}</code> {formatChangeType(change.change_type).toLowerCase()} in{' '}
                <Link to={`/endpoints/${change.endpoint}`}>{change.endpoint_name}</Link>
              </div>
              <div className="text-body-secondary small">
                Affected modules: {change.affected_modules.join(', ') || 'none mapped'} ·{' '}
                {formatDateTime(change.detected_at)}
              </div>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
