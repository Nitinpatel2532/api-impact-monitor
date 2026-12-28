import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Empty, ErrorAlert, Loading } from '../components/PageStates'
import Pagination from '../components/Pagination'
import { formatChangeType, formatDateTime } from '../format'
import { useApi } from '../hooks/useApi'

const SEVERITIES = {
  breaking: { label: 'Breaking', color: 'text-bg-danger' },
  warning: { label: 'Warning', color: 'text-bg-warning' },
  safe: { label: 'Safe', color: 'text-bg-success' },
}

export default function Changes() {
  // The filters are in the page URL, so a filtered page can be linked and reloaded.
  const [searchParams, setSearchParams] = useSearchParams()
  const endpoint = searchParams.get('endpoint') ?? ''
  const severity = searchParams.get('severity') ?? ''
  const [page, setPage] = useState(1)

  const { data: endpoints } = useApi('/endpoints/')
  const query = new URLSearchParams({ endpoint, severity, page })
  const { data, error, isLoading, reload } = useApi(`/changes/?${query}`, { refreshSeconds: 30 })

  function handleFilter(event) {
    const { name, value } = event.target
    const filters = { endpoint, severity, [name]: value }
    setSearchParams(Object.entries(filters).filter(([, text]) => text))
    setPage(1)
  }

  return (
    <>
      <h1 className="h3 mb-3">Schema changes</h1>
      <div className="row g-2 mb-4">
        <div className="col-sm-6 col-md-4">
          <select
            className="form-select"
            aria-label="Endpoint"
            name="endpoint"
            value={endpoint}
            onChange={handleFilter}
          >
            <option value="">All endpoints</option>
            {endpoints?.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name}
              </option>
            ))}
          </select>
        </div>
        <div className="col-sm-6 col-md-3">
          <select
            className="form-select"
            aria-label="Severity"
            name="severity"
            value={severity}
            onChange={handleFilter}
          >
            <option value="">All severities</option>
            {Object.entries(SEVERITIES).map(([value, { label }]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {data?.count === 0 && (
        <div className="card">
          <Empty title="No changes found">
            {endpoint || severity
              ? 'Try another filter.'
              : 'A change appears here when the structure of an API response changes.'}
          </Empty>
        </div>
      )}
      {data?.count > 0 && (
        <>
          <ul className="list-group">
            {data.results.map((change) => (
              <ChangeItem key={change.id} change={change} />
            ))}
          </ul>
          <Pagination data={data} page={page} onChange={setPage} />
        </>
      )}
    </>
  )
}

function ChangeItem({ change }) {
  const { label, color } = SEVERITIES[change.severity]
  const oldTypes = change.old_types.join(' or ') || 'not there'
  const newTypes = change.new_types.join(' or ') || 'not there'

  return (
    <li className="list-group-item py-3">
      <div className="d-flex flex-wrap align-items-center gap-2 mb-1">
        <span className={`badge ${color}`}>{label}</span>
        <code className="text-break">{change.field_path}</code>
        <span>{formatChangeType(change.change_type)}</span>
      </div>
      <div>
        {oldTypes} → {newTypes}
      </div>
      {change.severity !== 'safe' && (
        <div>
          Affected modules: <strong>{change.affected_modules.join(', ') || 'none mapped'}</strong>
        </div>
      )}
      <div className="text-body-secondary small">
        <Link to={`/endpoints/${change.endpoint}`}>{change.endpoint_name}</Link> · version{' '}
        {change.old_version} to {change.new_version} · {formatDateTime(change.detected_at)}
      </div>
    </li>
  )
}
