import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

// Gives { email, login, register, logout } to any component.
export const useAuth = () => useContext(AuthContext)
