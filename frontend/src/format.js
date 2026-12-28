const dateTime = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export const formatDateTime = (value) => (value ? dateTime.format(new Date(value)) : '—')

export const formatInterval = (minutes) =>
  minutes === 1 ? 'Every minute' : `Every ${minutes} minutes`
