import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/useAuth'
import Navbar from './Navbar'

// Pages for logged-in users. The real protection is in the API, this is only for the UI.
export function ProtectedRoute() {
  const { email } = useAuth()
  const location = useLocation()

  if (!email) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  return (
    <>
      <Navbar />
      <main className="container py-4">
        <Outlet />
      </main>
    </>
  )
}

// Login and register. After a login this sends the user to the page they wanted.
export function GuestRoute() {
  const { email } = useAuth()
  const location = useLocation()

  if (email) {
    return <Navigate to={location.state?.from ?? '/'} replace />
  }
  return (
    <main className="container py-5">
      <Outlet />
    </main>
  )
}
