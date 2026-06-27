import api from './api'

export async function getCareerRoles() {
  const { data } = await api.get('/api/career-roles')
  return data
}

export async function getCareerRole(roleName) {
  const { data } = await api.get(`/api/career-roles/${encodeURIComponent(roleName)}`)
  return data
}

export async function analyzeSkillGap(userSkills, targetRole) {
  const { data } = await api.post('/api/skill-gap-analysis', {
    user_skills: userSkills,
    target_role: targetRole,
  })
  return data
}

export async function generateRoadmapPreview(userSkills, targetRole) {
  const { data } = await api.post('/api/generate-roadmap', {
    user_skills: userSkills,
    target_role: targetRole,
  })
  return data
}

export async function recommendProjects(userSkills, targetRole, maxProjects = 6) {
  const { data } = await api.post('/api/recommend-projects', {
    user_skills: userSkills,
    target_role: targetRole,
    max_projects: maxProjects,
  })
  return data
}

export async function recommendCertifications(userSkills, targetRole, maxCertifications = 10) {
  const { data } = await api.post('/api/recommend-certifications', {
    user_skills: userSkills,
    target_role: targetRole,
    max_certifications: maxCertifications,
  })
  return data
}

export async function predictTimeline(userSkills, targetRole, hoursPerWeek) {
  const { data } = await api.post('/api/predict-timeline', {
    user_skills: userSkills,
    target_role: targetRole,
    hours_per_week: hoursPerWeek,
  })
  return data
}

// --- Persisted roadmaps + progress tracking ---

export async function saveRoadmap(targetRole, userSkills, hoursPerWeek) {
  const { data } = await api.post('/api/roadmaps', {
    target_role: targetRole,
    user_skills: userSkills,
    hours_per_week: hoursPerWeek || null,
  })
  return data
}

export async function getSavedRoadmaps() {
  const { data } = await api.get('/api/roadmaps')
  return data
}

export async function getRoadmapProgress(roadmapId) {
  const { data } = await api.get(`/api/roadmaps/${roadmapId}/progress`)
  return data
}

export async function updateSkillProgress(roadmapId, skillName, status) {
  const { data } = await api.patch(`/api/roadmaps/${roadmapId}/progress`, {
    skill_name: skillName,
    status,
  })
  return data
}
