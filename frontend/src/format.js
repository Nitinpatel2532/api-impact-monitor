const dateTime = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export const formatDateTime = (value) => (value ? dateTime.format(new Date(value)) : '—')

export const formatInterval = (minutes) =>
  minutes === 1 ? 'Every minute' : `Every ${minutes} minutes`

const hour = new Intl.DateTimeFormat('en-IN', { hour: 'numeric', hour12: true })

export const formatHour = (value) => hour.format(new Date(value))

export const formatMs = (value) => (value === null ? '—' : `${value.toLocaleString('en-IN')} ms`)

export const formatPercent = (value) => (value === null ? '—' : `${value}%`)

const CHANGE_LABELS = {
  removed: 'Removed',
  type_changed: 'Type changed',
  became_null: 'Became null',
  integer_to_decimal: 'Integer became decimal',
  added: 'Added',
}

export const formatChangeType = (changeType) => CHANGE_LABELS[changeType] ?? changeType

// "2 h 5 min". Without an end it counts until now.
export function formatDuration(start, end) {
  const minutes = Math.floor((new Date(end ?? Date.now()) - new Date(start)) / 60000)
  if (minutes < 1) return 'Less than a minute'

  const days = Math.floor(minutes / 1440)
  const hours = Math.floor((minutes % 1440) / 60)
  const parts = [
    [days, 'd'],
    [hours, 'h'],
    [minutes % 60, 'min'],
  ]
  return parts
    .filter(([value]) => value > 0)
    .map(([value, unit]) => `${value} ${unit}`)
    .join(' ')
}
