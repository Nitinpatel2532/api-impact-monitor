import { useState } from 'react'
import { formatDateTime } from '../format'
import { useApi } from '../hooks/useApi'
import { Empty, ErrorAlert, Loading } from './PageStates'
import Pagination from './Pagination'

export default function CheckHistory({ endpointId, refreshKey }) {
  const [page, setPage] = useState(1)
  const { data, error, isLoading, reload } = useApi(
    `/endpoints/${endpointId}/results/?page=${page}`,
    { refreshSeconds: 30, refreshKey },
  )

  return (
    <section className="card mb-4">
      <div className="card-body">
        <h2 className="h5 mb-3">Check history</h2>
        {isLoading && <Loading />}
        <ErrorAlert message={error} onRetry={reload} />
        {data?.count === 0 && (
          <Empty title="No checks yet">The first result appears here in about a minute.</Empty>
        )}
        {data?.count > 0 && (
          <>
            <div className="table-responsive">
              <table className="table align-middle mb-0">
                <thead>
                  <tr>
                    <th>Time</th>
                    <th>Result</th>
                    <th>Status code</th>
                    <th>Response time</th>
                    <th>Error</th>
                  </tr>
                </thead>
                <tbody>
                  {data.results.map((result) => (
                    <tr key={result.id}>
                      <td className="text-nowrap">{formatDateTime(result.checked_at)}</td>
                      <td className={result.is_success ? 'text-success' : 'text-danger'}>
                        {result.is_success ? 'OK' : 'Failed'}
                      </td>
                      <td>{result.status_code ?? '—'}</td>
                      <td>{result.response_time_ms === null ? '—' : `${result.response_time_ms} ms`}</td>
                      <td className="text-nowrap">{result.error || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Pagination data={data} page={page} onChange={setPage} />
          </>
        )}
      </div>
    </section>
  )
}
