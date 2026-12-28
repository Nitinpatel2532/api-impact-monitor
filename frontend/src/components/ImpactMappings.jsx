import { useState } from 'react'
import { client } from '../api/client'
import { readError } from '../api/errors'
import { useApi } from '../hooks/useApi'
import FormField from './FormField'
import { Empty, ErrorAlert, Loading } from './PageStates'

const EMPTY_FORM = { module_name: '', field_path: '' }
const NO_ERROR = { fields: {}, message: '' }

export default function ImpactMappings({ endpointId }) {
  const url = `/endpoints/${endpointId}/impacts/`
  const { data: mappings, error: loadError, isLoading, reload } = useApi(url)
  const [form, setForm] = useState(EMPTY_FORM)
  const [error, setError] = useState(NO_ERROR)
  const [isSaving, setIsSaving] = useState(false)

  const handleChange = (event) => setForm({ ...form, [event.target.name]: event.target.value })

  // Runs an API call, then shows the new list or the error.
  async function save(request) {
    setIsSaving(true)
    setError(NO_ERROR)
    try {
      await request()
      reload()
      return true
    } catch (requestError) {
      setError(readError(requestError))
      return false
    } finally {
      setIsSaving(false)
    }
  }

  async function handleAdd(event) {
    event.preventDefault()
    if (await save(() => client.post(url, form))) setForm(EMPTY_FORM)
  }

  return (
    <section className="card mb-4">
      <div className="card-body">
        <h2 className="h5 mb-1">Impact mapping</h2>
        <p className="text-body-secondary">
          Tell us which module of your app uses which field. Alerts will name the module.
        </p>
        {isLoading && <Loading />}
        <ErrorAlert message={loadError} onRetry={reload} />
        {mappings?.length === 0 && <Empty title="No modules mapped yet" />}
        {mappings?.length > 0 && (
          <ul className="list-group mb-3">
            {mappings.map((mapping) => (
              <li className="list-group-item d-flex align-items-center gap-3" key={mapping.id}>
                <div className="me-auto text-break">
                  <div className="fw-semibold">{mapping.module_name}</div>
                  <code>{mapping.field_path}</code>
                </div>
                <button
                  type="button"
                  className="btn btn-outline-danger btn-sm"
                  aria-label={`Remove ${mapping.module_name}, ${mapping.field_path}`}
                  disabled={isSaving}
                  onClick={() => save(() => client.delete(`${url}${mapping.id}/`))}
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}

        <ErrorAlert message={error.message} />
        <form className="row" onSubmit={handleAdd}>
          <div className="col-md-5">
            <FormField
              label="Module name"
              name="module_name"
              placeholder="Checkout page"
              maxLength={100}
              required
              value={form.module_name}
              onChange={handleChange}
              error={error.fields.module_name}
            />
          </div>
          <div className="col-md-7">
            <FormField
              label="Field"
              name="field_path"
              placeholder="data.items[].price"
              maxLength={500}
              autoCapitalize="none"
              spellCheck={false}
              required
              value={form.field_path}
              onChange={handleChange}
              error={error.fields.field_path}
              help="Use [] after a list, for example data.items[].price"
            />
          </div>
          <div>
            <button className="btn btn-outline-primary" disabled={isSaving}>
              Add mapping
            </button>
          </div>
        </form>
      </div>
    </section>
  )
}
