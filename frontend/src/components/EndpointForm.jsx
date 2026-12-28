import { useState } from 'react'
import { Link } from 'react-router-dom'
import { readError } from '../api/errors'
import FormField from './FormField'
import HeaderFields from './HeaderFields'
import { ErrorAlert } from './PageStates'

const NEW_ENDPOINT = { name: '', url: '', method: 'GET', interval: 5, header_names: [] }

// Used to add and to edit. "onSubmit" gets the data for the API.
export default function EndpointForm({ endpoint = NEW_ENDPOINT, onSubmit, cancelTo }) {
  const [form, setForm] = useState({
    name: endpoint.name,
    url: endpoint.url,
    method: endpoint.method,
    interval: endpoint.interval,
  })
  // The API never sends saved header values back. So saved headers cannot be
  // edited, they are kept as they are or replaced by new ones.
  const savedHeaders = endpoint.header_names
  const [keepHeaders, setKeepHeaders] = useState(savedHeaders.length > 0)
  const [headerRows, setHeaderRows] = useState([])
  const [error, setError] = useState({ fields: {}, message: '' })
  const [isSaving, setIsSaving] = useState(false)

  const fieldProps = (name) => ({
    name,
    value: form[name],
    onChange: (event) => setForm({ ...form, [name]: event.target.value }),
    error: error.fields[name],
  })

  async function handleSubmit(event) {
    event.preventDefault()
    setIsSaving(true)
    const data = { ...form }
    if (!keepHeaders) {
      data.headers = Object.fromEntries(headerRows.map((row) => [row.name.trim(), row.value]))
    }
    try {
      await onSubmit(data)
    } catch (requestError) {
      setError(readError(requestError))
      setIsSaving(false)
    }
  }

  return (
    <form className="card form-card" onSubmit={handleSubmit}>
      <div className="card-body">
        <ErrorAlert message={error.message} />
        <FormField label="Name" maxLength={100} required placeholder="Products API" {...fieldProps('name')} />
        <FormField
          label="URL"
          type="url"
          maxLength={500}
          required
          placeholder="https://api.example.com/products"
          {...fieldProps('url')}
        />
        <div className="row">
          <div className="col-sm-6">
            <FormField label="Method" as="select" {...fieldProps('method')}>
              <option>GET</option>
              <option>POST</option>
            </FormField>
          </div>
          <div className="col-sm-6">
            <FormField
              label="Check every (minutes)"
              type="number"
              min={1}
              max={1440}
              required
              {...fieldProps('interval')}
            />
          </div>
        </div>

        <fieldset className="mb-4">
          <legend className="fs-6">Request headers (optional)</legend>
          {savedHeaders.length > 0 && (
            <div className="form-check mb-2">
              <input
                id="keep-headers"
                type="checkbox"
                className="form-check-input"
                checked={keepHeaders}
                onChange={(event) => setKeepHeaders(event.target.checked)}
              />
              <label className="form-check-label" htmlFor="keep-headers">
                Keep the saved headers: <code>{savedHeaders.join(', ')}</code>
              </label>
            </div>
          )}
          {!keepHeaders && <HeaderFields rows={headerRows} onChange={setHeaderRows} />}
          {error.fields.headers && <div className="text-danger small mt-2">{error.fields.headers}</div>}
          <div className="form-text">Values are encrypted and never shown again.</div>
        </fieldset>

        <button className="btn btn-primary me-2" disabled={isSaving}>
          {isSaving ? 'Saving…' : 'Save'}
        </button>
        <Link className="btn btn-outline-secondary" to={cancelTo}>
          Cancel
        </Link>
      </div>
    </form>
  )
}
