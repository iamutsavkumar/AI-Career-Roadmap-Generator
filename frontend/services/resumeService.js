import api from './api'

export async function uploadResume(file) {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/api/upload-resume', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function parseResume(resumeId) {
  const { data } = await api.post(`/api/parse-resume/${resumeId}`)
  return data
}

export async function getResumes() {
  const { data } = await api.get('/api/resumes')
  return data
}

export async function getResume(resumeId) {
  const { data } = await api.get(`/api/resumes/${resumeId}`)
  return data
}

export async function deleteResume(resumeId) {
  await api.delete(`/api/resumes/${resumeId}`)
}

export async function scoreResume(resumeId, targetRole) {
  const { data } = await api.post(`/api/resumes/${resumeId}/score`, {
    target_role: targetRole || null,
  })
  return data
}

export async function matchJobDescription(resumeData, jobDescription) {
  const { data } = await api.post('/api/match-job-description', {
    resume_data: resumeData,
    job_description: jobDescription,
  })
  return data
}
