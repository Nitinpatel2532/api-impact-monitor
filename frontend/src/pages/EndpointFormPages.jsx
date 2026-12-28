import { useNavigate, useParams } from 'react-router-dom'
import { client } from '../api/client'
import EndpointForm from '../components/EndpointForm'
import { ErrorAlert, Loading } from '../components/PageStates'
import { useApi } from '../hooks/useApi'

export function NewEndpoint() {
  const navigate = useNavigate()

  async function handleSubmit(data) {
    const response = await client.post('/endpoints/', data)
    navigate(`/endpoints/${response.data.id}`)
  }

  return (
    <>
      <h1 className="h3 mb-4">Add endpoint</h1>
      <EndpointForm onSubmit={handleSubmit} cancelTo="/endpoints" />
    </>
  )
}

export function EditEndpoint() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { data: endpoint, error, isLoading, reload } = useApi(`/endpoints/${id}/`)

  async function handleSubmit(data) {
    await client.patch(`/endpoints/${id}/`, data)
    navigate(`/endpoints/${id}`)
  }

  return (
    <>
      <h1 className="h3 mb-4">Edit endpoint</h1>
      {isLoading && <Loading />}
      <ErrorAlert message={error} onRetry={reload} />
      {endpoint && (
        <EndpointForm endpoint={endpoint} onSubmit={handleSubmit} cancelTo={`/endpoints/${id}`} />
      )}
    </>
  )
}
