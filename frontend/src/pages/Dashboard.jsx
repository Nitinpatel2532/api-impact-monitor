import { useEffect, useState } from 'react'
import { client } from '../api/client'
import { readError } from '../api/errors'

export default function Dashboard() {
  const [endpoints, setEndpoints] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    client
      .get('/endpoints/')
      .then((response) => setEndpoints(response.data))
      .catch((requestError) => setError(readError(requestError).message))
  }, [])

  return (
    <>
      <h1 className="h3 mb-4">Dashboard</h1>
      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}
      {!error && !endpoints && <p>Loading…</p>}
      {endpoints && <p>Endpoints you monitor: {endpoints.length}</p>}
    </>
  )
}
