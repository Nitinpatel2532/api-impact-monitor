import { lazy, Suspense } from 'react'
import { formatMs, formatPercent } from '../format'
import { useApi } from '../hooks/useApi'
import { ErrorAlert, Loading } from './PageStates'
import StatTile from './StatTile'

// Recharts is big, so it is downloaded only when a page shows charts.
const HourlyCharts = lazy(() => import('./HourlyCharts'))

// Numbers and charts of one endpoint. Hidden until the first check is done.
export default function EndpointStats({ endpointId, refreshKey }) {
  const { data, error, isLoading, reload } = useApi(`/analytics/summary/?endpoint=${endpointId}`, {
    refreshSeconds: 30,
    refreshKey,
  })
  const hasChecks = data !== null && data.uptime_percent !== null

  return (
    <>
      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {hasChecks && (
        <>
          <div className="row g-3 mb-3">
            <StatTile label="Uptime, last 24 hours" value={formatPercent(data.uptime_percent)} />
            <StatTile label="Average response time" value={formatMs(data.average_response_time_ms)} />
          </div>
          <Suspense fallback={<Loading />}>
            <HourlyCharts hourly={data.hourly} />
          </Suspense>
        </>
      )}
    </>
  )
}
