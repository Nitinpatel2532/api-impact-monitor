import { useState } from 'react'
import { Link } from 'react-router-dom'
import { client } from '../api/client'
import { readError } from '../api/errors'
import { Empty, ErrorAlert, Loading } from '../components/PageStates'
import StatusBadge from '../components/StatusBadge'
import { formatDateTime, formatInterval } from '../format'
import { useApi } from '../hooks/useApi'

export default function Endpoints() {
  const { data: endpoints, error, isLoading, reload } = useApi('/endpoints/', { refreshSeconds: 30 })
  const [actionError, setActionError] = useState('')
  const [busyId, setBusyId] = useState(null)

  async function runAction(endpoint, request) {
    setBusyId(endpoint.id)
    setActionError('')
    try {
      await request(`/endpoints/${endpoint.id}/`)
      reload()
    } catch (requestError) {
      setActionError(readError(requestError).message)
    } finally {
      setBusyId(null)
    }
  }

  const togglePause = (endpoint) =>
    runAction(endpoint, (url) => client.patch(url, { is_active: !endpoint.is_active }))

  function handleDelete(endpoint) {
    if (window.confirm(`Delete "${endpoint.name}" and all its history?`)) {
      runAction(endpoint, (url) => client.delete(url))
    }
  }

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1 className="h3 mb-0">Endpoints</h1>
        <Link className="btn btn-primary" to="/endpoints/new">
          Add endpoint
        </Link>
      </div>

      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      <ErrorAlert message={actionError} />
      {endpoints?.length === 0 && (
        <div className="card">
          <Empty title="No endpoints yet">Add the first API you want to monitor.</Empty>
        </div>
      )}
      {endpoints?.length > 0 && (
        <ul className="list-group">
          {endpoints.map((endpoint) => (
            <li className="list-group-item py-3" key={endpoint.id}>
              <div className="d-flex flex-wrap align-items-center gap-2">
                <div className="endpoint-info me-auto">
                  <Link className="fw-semibold text-break me-2" to={`/endpoints/${endpoint.id}`}>
                    {endpoint.name}
                  </Link>
                  <StatusBadge status={endpoint.status} />
                  <div className="text-truncate">
                    {endpoint.method} {endpoint.url}
                  </div>
                  <div className="text-body-secondary small">
                    {formatInterval(endpoint.interval)} · Last check:{' '}
                    {formatDateTime(endpoint.last_checked_at)}
                  </div>
                </div>
                <div className="btn-group btn-group-sm">
                  <Link className="btn btn-outline-secondary" to={`/endpoints/${endpoint.id}/edit`}>
                    Edit
                  </Link>
                  <button
                    type="button"
                    className="btn btn-outline-secondary"
                    disabled={busyId === endpoint.id}
                    onClick={() => togglePause(endpoint)}
                  >
                    {endpoint.is_active ? 'Pause' : 'Resume'}
                  </button>
                  <button
                    type="button"
                    className="btn btn-outline-danger"
                    disabled={busyId === endpoint.id}
                    onClick={() => handleDelete(endpoint)}
                  >
                    Delete
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </>
  )
}
