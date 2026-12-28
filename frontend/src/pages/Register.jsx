import { Link, useLocation } from 'react-router-dom'
import AuthForm from '../components/AuthForm'
import { useAuth } from '../context/useAuth'

export default function Register() {
  const { register } = useAuth()
  const { state } = useLocation()

  return (
    <AuthForm
      title="Create an account"
      buttonText="Create account"
      passwordProps={{ autoComplete: 'new-password', help: 'At least 8 characters.' }}
      onSubmit={register}
    >
      Already have an account?{' '}
      <Link to="/login" state={state}>
        Log in
      </Link>
    </AuthForm>
  )
}
