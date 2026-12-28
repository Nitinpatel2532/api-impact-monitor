import { Link, useLocation } from 'react-router-dom'
import AuthForm from '../components/AuthForm'
import { useAuth } from '../context/useAuth'

export default function Login() {
  const { login } = useAuth()
  const { state } = useLocation()

  return (
    <AuthForm
      title="Log in"
      buttonText="Log in"
      passwordProps={{ autoComplete: 'current-password' }}
      onSubmit={login}
    >
      New here?{' '}
      <Link to="/register" state={state}>
        Create an account
      </Link>
    </AuthForm>
  )
}
