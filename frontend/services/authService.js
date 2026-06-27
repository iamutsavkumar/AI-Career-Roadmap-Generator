import api from './api'

export async function register({ full_name, email, password }) {
  const { data } = await api.post('/api/auth/register', { full_name, email, password })
  return data
}

export async function login({ email, password }) {
  const { data } = await api.post('/api/auth/login', { email, password })
  return data
}

export async function getProfile() {
  const { data } = await api.get('/api/auth/profile')
  return data
}

export async function logout() {
  try {
    await api.post('/api/auth/logout')
  } finally {
    localStorage.removeItem('waypoint_token')
    localStorage.removeItem('waypoint_user')
  }
}
