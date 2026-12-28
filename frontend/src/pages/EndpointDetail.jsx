import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { client } from '../api/client'
import { readError } from '../api/errors'
import CheckHistory from '../components/CheckHistory'
import EndpointStats from '../components/EndpointStats'
import ImpactMappings from '../components/ImpactMappings'
import { ErrorAlert, Loading } from '../components/PageStates'
import StatusBadge from '../components/StatusBadge'
import { formatInterval } from '../format'
import { useApi } from '../hooks/useApi'

export default function EndpointDetail() {
  const { id } = useParams()
  const { data: endpoint, error, isLoading, reload } = useApi(`/endpoints/${id}/`, {
    refreshSeconds: 30,
  })
  const [checkError, setCheckError] = useState('')
  const [isChecking, setIsChecking] = useState(false)
  const [checkCount, setCheckCount] = useState(0)

  async function handleCheckNow() {
    setIsChecking(true)
    setCheckError('')
    try {
      await client.post(`/endpoints/${id}/check-now/`)
      setCheckCount(checkCount + 1)
      reload()
    } catch (requestError) {
      setCheckError(readError(requestError).message)
    } finally {
      setIsChecking(false)
    }
  }

  return (
    <>
      <Link to="/endpoints">← Endpoints</Link>
      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {endpoint && (
        <>
          <div className="d-flex flex-wrap align-items-start gap-3 mt-2 mb-4">
            <div className="me-auto">
              <h1 className="h3 text-break mb-1">{endpoint.name}</h1>
              <StatusBadge status={endpoint.status} />
              <div className="text-break mt-2">
                {endpoint.method} {endpoint.url}
              </div>
              <div className="text-body-secondary">
                {endpoint.is_active ? formatInterval(endpoint.interval) : 'Automatic checks are paused'}
              </div>
              <Link to={`/changes?endpoint=${id}`}>Schema changes</Link>
            </div>
            <div>
              <button
                type="button"
                className="btn btn-primary me-2"
                disabled={isChecking}
                onClick={handleCheckNow}
              >
                {isChecking ? 'Checking…' : 'Check now'}
              </button>
              <Link className="btn btn-outline-secondary" to={`/endpoints/${id}/edit`}>
                Edit
              </Link>
            </div>
          </div>
          <ErrorAlert message={checkError} />
          {/* checkCount changes after "Check now", so the new check is visible at once. */}
          <EndpointStats endpointId={id} refreshKey={checkCount} />
          <ImpactMappings endpointId={id} />
          <CheckHistory endpointId={id} refreshKey={checkCount} />
        </>
      )}
    </>
  )
}
