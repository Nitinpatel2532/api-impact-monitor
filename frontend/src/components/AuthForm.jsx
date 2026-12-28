import { useState } from 'react'
import { readError } from '../api/errors'
import FormField from './FormField'

// Login and register have the same fields, so they share this form.
export default function AuthForm({ title, buttonText, passwordProps, onSubmit, children }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState({ fields: {}, message: '' })
  const [isSending, setIsSending] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setIsSending(true)
    setError({ fields: {}, message: '' })
    try {
      // On success GuestRoute moves to the next page.
      await onSubmit(email.trim().toLowerCase(), password)
    } catch (requestError) {
      setError(readError(requestError))
      setIsSending(false)
    }
  }

  return (
    <div className="card auth-card mx-auto shadow-sm">
      <div className="card-body p-4">
        <p className="text-body-secondary mb-1">API Impact Monitor</p>
        <h1 className="h4 mb-4">{title}</h1>
        {error.message && (
          <div className="alert alert-danger" role="alert">
            {error.message}
          </div>
        )}
        <form onSubmit={handleSubmit}>
          <FormField
            label="Email"
            type="email"
            autoComplete="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            error={error.fields.email}
          />
          <FormField
            label="Password"
            type="password"
            required
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            error={error.fields.password}
            {...passwordProps}
          />
          <button className="btn btn-primary w-100" disabled={isSending}>
            {isSending ? 'Please wait…' : buttonText}
          </button>
        </form>
        <p className="mt-3 mb-0 text-center">{children}</p>
      </div>
    </div>
  )
}
