// Errors can be nested, for example { headers: { "X-Key": ["message"] } }.
const joinMessages = (value) =>
  value !== null && typeof value === 'object'
    ? Object.values(value).map(joinMessages).join(' ')
    : String(value)

// Django REST Framework sends { field: ["message"] } or { detail: "message" }.
// Returns { fields: { name: "message" }, message: "text for the whole form" }.
export function readError(error) {
  const data = error.response?.data
  if (!error.response) {
    return { fields: {}, message: 'Cannot reach the server. Please try again.' }
  }
  if (error.response.status === 404) {
    return { fields: {}, message: 'This item was not found.' }
  }
  if (error.response.status >= 500 || typeof data !== 'object' || data === null) {
    return { fields: {}, message: 'Something went wrong. Please try again.' }
  }

  const { detail, non_field_errors: formErrors, ...others } = data
  const fields = {}
  for (const [name, messages] of Object.entries(others)) {
    fields[name] = joinMessages(messages)
  }
  return { fields, message: detail ?? formErrors?.join(' ') ?? '' }
}
