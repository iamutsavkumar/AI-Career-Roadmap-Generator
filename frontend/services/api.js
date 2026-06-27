import axios from 'axios'

// Vite exposes env vars prefixed with VITE_ on import.meta.env.
// Falls back to localhost:8000 for local dev against the FastAPI backend.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
})

// Attach the JWT access token (if present) to every outgoing request.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('waypoint_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// On 401 (expired/invalid token), clear the stored session and redirect to
// login rather than leaving the app in a broken half-authenticated state.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('waypoint_token')
      localStorage.removeItem('waypoint_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

/**
 * Extract a human-readable error message from an API error response.
 * The backend's exception handlers always return { error, detail }.
 */
export function getApiErrorMessage(error) {
  const detail = error?.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    // Pydantic validation error array
    return detail.map((d) => d.msg || JSON.stringify(d)).join(' ')
  }
  return error?.message || 'Something went wrong. Please try again.'
}

export default api
