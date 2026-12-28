// Django REST Framework sends { field: ["message"] } or { detail: "message" }.
// Returns { fields: { name: "message" }, message: "text for the whole form" }.
export function readError(error) {
  const data = error.response?.data
  if (!error.response) {
    return { fields: {}, message: 'Cannot reach the server. Please try again.' }
  }
  if (error.response.status >= 500 || typeof data !== 'object' || data === null) {
    return { fields: {}, message: 'Something went wrong. Please try again.' }
  }

  const { detail, non_field_errors: formErrors, ...others } = data
  const fields = {}
  for (const [name, messages] of Object.entries(others)) {
    fields[name] = [messages].flat().join(' ')
  }
  return { fields, message: detail ?? formErrors?.join(' ') ?? '' }
}
