import { defineStore } from 'pinia'
import { ref } from 'vue'
import { userApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('access_token') || '')

  async function login(credentials) {
    const res = await userApi.login(credentials)
    token.value = res.data.access_token
    localStorage.setItem('access_token', res.data.access_token)
    localStorage.setItem('refresh_token', res.data.refresh_token)
    await fetchUser()
  }

  async function register(data) {
    await userApi.register(data)
  }

  async function fetchUser() {
    const res = await userApi.getMe()
    user.value = res.data
  }

  function logout() {
    user.value = null
    token.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  return { user, token, login, register, fetchUser, logout }
})
