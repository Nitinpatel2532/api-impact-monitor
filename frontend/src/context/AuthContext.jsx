import { useEffect, useState } from 'react'
import { authClient, setLogoutHandler } from '../api/client'
import { clearLogin, getEmail, saveLogin } from '../api/tokens'
import { AuthContext } from './useAuth'

export function AuthProvider({ children }) {
  // The email of the logged-in user, or null.
  const [email, setEmail] = useState(getEmail)

  useEffect(() => {
    // The API client calls this when the refresh token has expired.
    setLogoutHandler(() => setEmail(null))
  }, [])

  async function login(newEmail, password) {
    const { data } = await authClient.post('/auth/login/', { email: newEmail, password })
    saveLogin({ ...data, email: newEmail })
    setEmail(newEmail)
  }

  async function register(newEmail, password) {
    await authClient.post('/auth/register/', { email: newEmail, password })
    await login(newEmail, password)
  }

  function logout() {
    clearLogin()
    setEmail(null)
  }

  return <AuthContext value={{ email, login, register, logout }}>{children}</AuthContext>
}
