import api from '@/utils/request'

export const userApi = {
  register(data) {
    return api.post('/api/users/register', data)
  },
  login(data) {
    return api.post('/api/users/login', data)
  },
  refresh(data) {
    return api.post('/api/users/refresh', data)
  },
  getMe() {
    return api.get('/api/users/me')
  },
  updateMe(data) {
    return api.put('/api/users/me', data)
  },
  uploadAvatar(file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/api/users/me/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export const bookmarkApi = {
  list(params) {
    return api.get('/api/bookmarks/', { params })
  },
  get(id) {
    return api.get(`/api/bookmarks/${id}`)
  },
  create(data) {
    return api.post('/api/bookmarks/', data)
  },
  update(id, data) {
    return api.put(`/api/bookmarks/${id}`, data)
  },
  delete(id) {
    return api.delete(`/api/bookmarks/${id}`)
  },
  addTags(id, tagIds) {
    return api.post(`/api/bookmarks/${id}/tags`, { tag_ids: tagIds })
  },
  removeTag(id, tagId) {
    return api.delete(`/api/bookmarks/${id}/tags/${tagId}`)
  },
  stats() {
    return api.get('/api/bookmarks/stats')
  },
  asyncData(id) {
    return api.post(`/api/bookmarks/async_data`, { bookmark_id: id })
  },
}

export const categoryApi = {
  list() {
    return api.get('/api/categories/')
  },
  create(data) {
    return api.post('/api/categories/', data)
  },
  update(id, data) {
    return api.put(`/api/categories/${id}`, data)
  },
  delete(id) {
    return api.delete(`/api/categories/${id}`)
  },
}

export const tagApi = {
  list() {
    return api.get('/api/tags/')
  },
  create(data) {
    return api.post('/api/tags/', data)
  },
  update(id, data) {
    return api.put(`/api/tags/${id}`, data)
  },
  delete(id) {
    return api.delete(`/api/tags/${id}`)
  },
}
