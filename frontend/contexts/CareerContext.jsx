import { createContext, useContext, useState, useEffect } from 'react'

const CareerContext = createContext(null)

const STORAGE_KEY = 'waypoint_career_context'

function loadInitial() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) return JSON.parse(raw)
  } catch {
    // ignore parse errors, fall through to defaults
  }
  return { targetRole: '', userSkills: [], activeResume: null, activeRoadmapId: null }
}

export function CareerProvider({ children }) {
  const [state, setState] = useState(loadInitial)

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  }, [state])

  const setTargetRole = (targetRole) => setState((s) => ({ ...s, targetRole }))
  const setUserSkills = (userSkills) => setState((s) => ({ ...s, userSkills }))
  const setActiveResume = (activeResume) => setState((s) => ({ ...s, activeResume }))
  const setActiveRoadmapId = (activeRoadmapId) => setState((s) => ({ ...s, activeRoadmapId }))

  return (
    <CareerContext.Provider
      value={{ ...state, setTargetRole, setUserSkills, setActiveResume, setActiveRoadmapId }}
    >
      {children}
    </CareerContext.Provider>
  )
}

export function useCareer() {
  const ctx = useContext(CareerContext)
  if (!ctx) throw new Error('useCareer must be used within a CareerProvider')
  return ctx
}
