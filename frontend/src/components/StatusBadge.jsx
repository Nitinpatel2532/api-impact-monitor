const STATUSES = {
  up: { label: 'Up', color: 'text-bg-success' },
  failing: { label: 'Last check failed', color: 'text-bg-warning' },
  down: { label: 'Down', color: 'text-bg-danger' },
  paused: { label: 'Paused', color: 'text-bg-secondary' },
  pending: { label: 'Not checked yet', color: 'text-bg-light border' },
}

export default function StatusBadge({ status }) {
  const { label, color } = STATUSES[status]
  return <span className={`badge ${color}`}>{label}</span>
}
