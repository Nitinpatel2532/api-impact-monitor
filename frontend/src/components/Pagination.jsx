// "data" is one page from Django: { count, next, previous, results }.
export default function Pagination({ data, page, onChange }) {
  if (!data.next && !data.previous) return null
  return (
    <div className="d-flex justify-content-between align-items-center mt-3">
      <button
        type="button"
        className="btn btn-outline-secondary btn-sm"
        disabled={!data.previous}
        onClick={() => onChange(page - 1)}
      >
        Newer
      </button>
      <span className="text-body-secondary small">Page {page}</span>
      <button
        type="button"
        className="btn btn-outline-secondary btn-sm"
        disabled={!data.next}
        onClick={() => onChange(page + 1)}
      >
        Older
      </button>
    </div>
  )
}
