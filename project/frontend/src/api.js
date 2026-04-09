import axios from 'axios'

export function recognizeCard(file) {
  const formData = new FormData()
  formData.append('file', file)
  return axios.post('/recognize', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
