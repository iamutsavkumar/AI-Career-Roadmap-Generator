import api from './api'

export async function generateInterviewQuestions({ targetRole, userSkills, resumeData, difficulty }) {
  const { data } = await api.post('/api/generate-interview-questions', {
    target_role: targetRole,
    user_skills: userSkills || [],
    resume_data: resumeData || null,
    difficulty: difficulty || null,
  })
  return data
}

export async function sendChatMessage({ message, sessionId, targetRole, userSkills }) {
  const { data } = await api.post('/api/chat', {
    message,
    session_id: sessionId || null,
    target_role: targetRole || null,
    user_skills: userSkills || null,
  })
  return data
}

export async function getChatSessions() {
  const { data } = await api.get('/api/chat/sessions')
  return data
}

export async function getChatHistory(sessionId) {
  const { data } = await api.get(`/api/chat/sessions/${sessionId}`)
  return data
}
