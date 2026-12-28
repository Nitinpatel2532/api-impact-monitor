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
