import { Link } from 'react-router-dom'
import { ErrorAlert, Loading } from '../components/PageStates'
import { useApi } from '../hooks/useApi'

export default function Dashboard() {
  const { data: endpoints, error, isLoading, reload } = useApi('/endpoints/')

  return (
    <>
      <h1 className="h3 mb-4">Dashboard</h1>
      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {endpoints && (
        <p>
          Endpoints you monitor: <Link to="/endpoints">{endpoints.length}</Link>
        </p>
      )}
    </>
  )
}
