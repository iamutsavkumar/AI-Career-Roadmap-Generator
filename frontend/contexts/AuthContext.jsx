import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import * as authService from '../services/authService'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('waypoint_token')
    if (!token) {
      setIsLoading(false)
      return
    }
    authService
      .getProfile()
      .then((profile) => setUser(profile))
      .catch(() => {
        localStorage.removeItem('waypoint_token')
        localStorage.removeItem('waypoint_user')
      })
      .finally(() => setIsLoading(false))
  }, [])

  const login = useCallback(async (email, password) => {
    const token = await authService.login({ email, password })
    localStorage.setItem('waypoint_token', token.access_token)
    const profile = await authService.getProfile()
    localStorage.setItem('waypoint_user', JSON.stringify(profile))
    setUser(profile)
    return profile
  }, [])

  const register = useCallback(async (fullName, email, password) => {
    const result = await authService.register({ full_name: fullName, email, password })
    localStorage.setItem('waypoint_token', result.token.access_token)
    localStorage.setItem('waypoint_user', JSON.stringify(result.user))
    setUser(result.user)
    return result.user
  }, [])

  const logout = useCallback(async () => {
    await authService.logout()
    setUser(null)
  }, [])

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider')
  return ctx
}
