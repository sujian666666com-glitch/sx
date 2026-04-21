import axios from 'axios'

export function recognizeCard(file, templateId) {
  const formData = new FormData()
  formData.append('file', file)
  if (templateId) formData.append('template_id', templateId)
  return axios.post('/recognize', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function listTemplates() {
  return axios.get('/templates')
}

export function getTemplate(id) {
  return axios.get(`/templates/${id}`)
}

export function saveTemplate(template) {
  return axios.post('/templates', template)
}

export function deleteTemplate(id) {
  return axios.delete(`/templates/${id}`)
}
