import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <main className="container py-5 text-center">
      <h1 className="h3">Page not found</h1>
      <Link to="/">Go to the dashboard</Link>
    </main>
  )
}
