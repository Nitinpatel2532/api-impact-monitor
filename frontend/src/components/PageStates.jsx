export function Loading() {
  return (
    <div className="d-flex align-items-center gap-2 text-body-secondary py-3" role="status">
      <span className="spinner-border spinner-border-sm" aria-hidden="true" />
      Loading…
    </div>
  )
}

export function ErrorAlert({ message, onRetry }) {
  if (!message) return null
  return (
    <div className="alert alert-danger d-flex align-items-center gap-3" role="alert">
      <span className="me-auto">{message}</span>
      {onRetry && (
        <button type="button" className="btn btn-outline-danger btn-sm" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  )
}

export function Empty({ title, children }) {
  return (
    <div className="text-center text-body-secondary py-4">
      <p className="fw-semibold mb-1">{title}</p>
      {children}
    </div>
  )
}
