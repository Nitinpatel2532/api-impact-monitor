import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../context/useAuth'

const LINKS = [
  { to: '/', label: 'Dashboard' },
  { to: '/endpoints', label: 'Endpoints' },
  { to: '/changes', label: 'Changes' },
  { to: '/incidents', label: 'Incidents' },
]

export default function Navbar() {
  const { email, logout } = useAuth()
  const [isOpen, setIsOpen] = useState(false) // Only used on small screens.

  return (
    <nav className="navbar navbar-expand-md bg-dark" data-bs-theme="dark">
      <div className="container">
        <Link className="navbar-brand fw-semibold" to="/">
          API Impact Monitor
        </Link>
        <button
          type="button"
          className="navbar-toggler"
          aria-label="Toggle menu"
          aria-expanded={isOpen}
          onClick={() => setIsOpen(!isOpen)}
        >
          <span className="navbar-toggler-icon" />
        </button>

        <div className={`navbar-collapse collapse ${isOpen ? 'show' : ''}`}>
          <ul className="navbar-nav me-auto">
            {LINKS.map(({ to, label }) => (
              <li className="nav-item" key={to}>
                <NavLink className="nav-link" to={to} end={to === '/'} onClick={() => setIsOpen(false)}>
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>
          <span className="navbar-text me-3 text-break">{email}</span>
          <button type="button" className="btn btn-outline-light btn-sm" onClick={logout}>
            Log out
          </button>
        </div>
      </div>
    </nav>
  )
}
