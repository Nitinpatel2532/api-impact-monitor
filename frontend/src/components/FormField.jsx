import { useId } from 'react'

// An input with its label and error message. Extra props go to the input.
export default function FormField({ label, error, help, ...inputProps }) {
  const id = useId()
  const note = error || help

  return (
    <div className="mb-3">
      <label className="form-label" htmlFor={id}>
        {label}
      </label>
      <input
        id={id}
        className={`form-control ${error ? 'is-invalid' : ''}`}
        aria-invalid={Boolean(error)}
        aria-describedby={note ? `${id}-note` : undefined}
        {...inputProps}
      />
      {note && (
        <div id={`${id}-note`} className={error ? 'invalid-feedback' : 'form-text'}>
          {note}
        </div>
      )}
    </div>
  )
}
