export default function StatTile({ label, value, isBad = false }) {
  return (
    <div className="col-6 col-lg-3">
      <div className="card h-100">
        <div className="card-body">
          <div className="text-body-secondary">{label}</div>
          <div className={`fs-3 fw-semibold ${isBad ? 'text-danger' : ''}`}>{value}</div>
        </div>
      </div>
    </div>
  )
}
