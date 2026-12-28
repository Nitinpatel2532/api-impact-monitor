import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Empty, ErrorAlert, Loading } from '../components/PageStates'
import Pagination from '../components/Pagination'
import { formatDateTime, formatDuration } from '../format'
import { useApi } from '../hooks/useApi'

export default function Incidents() {
  const [page, setPage] = useState(1)
  const { data, error, isLoading, reload } = useApi(`/incidents/?page=${page}`, {
    refreshSeconds: 30,
  })

  return (
    <>
      <h1 className="h3 mb-1">Incidents</h1>
      <p className="text-body-secondary mb-4">
        An incident opens after 2 failed checks in a row and closes on the next success.
      </p>
      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {data?.count === 0 && (
        <div className="card">
          <Empty title="No incidents">None of your APIs has been down.</Empty>
        </div>
      )}
      {data?.count > 0 && (
        <>
          <ul className="list-group">
            {data.results.map((incident) => (
              <IncidentItem key={incident.id} incident={incident} />
            ))}
          </ul>
          <Pagination data={data} page={page} onChange={setPage} />
        </>
      )}
    </>
  )
}

function IncidentItem({ incident }) {
  const isOpen = incident.resolved_at === null
  return (
    <li className="list-group-item py-3">
      <div className="d-flex flex-wrap align-items-center gap-2 mb-1">
        <span className={`badge ${isOpen ? 'text-bg-danger' : 'text-bg-success'}`}>
          {isOpen ? 'Down' : 'Resolved'}
        </span>
        <Link className="fw-semibold text-break" to={`/endpoints/${incident.endpoint}`}>
          {incident.endpoint_name}
        </Link>
        <span>{formatDuration(incident.started_at, incident.resolved_at)}</span>
      </div>
      <div>{incident.reason}</div>
      <div className="text-body-secondary small">
        {formatDateTime(incident.started_at)} to{' '}
        {isOpen ? 'now' : formatDateTime(incident.resolved_at)}
      </div>
    </li>
  )
}
