import axios from 'axios'
import { clearLogin, getAccessToken, getRefreshToken, saveAccessToken } from './tokens'

const baseURL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api'

// For login, register and refresh. It has no interceptors, because a 401 from
// login means a wrong password, not an expired token.
export const authClient = axios.create({ baseURL })

// For every request that needs a login.
export const client = axios.create({ baseURL })

let onLogout = () => {}
export function setLogoutHandler(handler) {
  onLogout = handler
}

client.interceptors.request.use((config) => {
  config.headers.Authorization = `Bearer ${getAccessToken()}`
  return config
})

// If five requests get a 401 together, they all wait for this one refresh.
let refreshing = null

function refreshAccessToken() {
  refreshing ??= authClient
    .post('/auth/refresh/', { refresh: getRefreshToken() })
    .then((response) => saveAccessToken(response.data.access))
    .finally(() => {
      refreshing = null
    })
  return refreshing
}

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const request = error.config
    if (error.response?.status !== 401 || request.alreadyRetried) {
      throw error
    }

    try {
      await refreshAccessToken()
    } catch (refreshError) {
      // Log out only if the server rejected the token, not when the server is down.
      if ([400, 401].includes(refreshError.response?.status)) {
        clearLogin()
        onLogout()
      }
      throw refreshError
    }

    request.alreadyRetried = true
    return client(request)
  },
)
