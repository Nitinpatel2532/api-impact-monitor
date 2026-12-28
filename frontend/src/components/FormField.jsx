import { useId } from 'react'

// An input or select with its label and error message. Extra props go to the input.
export default function FormField({ label, error, help, as: Tag = 'input', ...inputProps }) {
  const id = useId()
  const note = error || help

  return (
    <div className="mb-3">
      <label className="form-label" htmlFor={id}>
        {label}
      </label>
      <Tag
        id={id}
        className={`${Tag === 'select' ? 'form-select' : 'form-control'} ${error ? 'is-invalid' : ''}`}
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
