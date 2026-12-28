// Rows of request headers. "rows" is a list of { name, value }.
export default function HeaderFields({ rows, onChange }) {
  const updateRow = (index, change) =>
    onChange(rows.map((row, position) => (position === index ? { ...row, ...change } : row)))

  return (
    <>
      {rows.map((row, index) => (
        <div className="input-group mb-2" key={index}>
          <input
            className="form-control"
            aria-label={`Header ${index + 1} name`}
            placeholder="Authorization"
            required
            value={row.name}
            onChange={(event) => updateRow(index, { name: event.target.value })}
          />
          <input
            className="form-control"
            aria-label={`Header ${index + 1} value`}
            placeholder="Value"
            autoComplete="off"
            required
            value={row.value}
            onChange={(event) => updateRow(index, { value: event.target.value })}
          />
          <button
            type="button"
            className="btn btn-outline-secondary"
            aria-label={`Remove header ${index + 1}`}
            onClick={() => onChange(rows.filter((_, position) => position !== index))}
          >
            Remove
          </button>
        </div>
      ))}
      <button
        type="button"
        className="btn btn-outline-secondary btn-sm"
        onClick={() => onChange([...rows, { name: '', value: '' }])}
      >
        Add header
      </button>
    </>
  )
}
