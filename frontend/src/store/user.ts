import { defineStore } from 'pinia'
import { loginApi, meApi, type LoginPayload, type UserProfile } from '@/api/auth'
import {
  clearAuthStorage,
  getRole,
  getToken,
  getUserRaw,
  setRole,
  setToken,
  setUserRaw,
} from '@/utils/token'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: getToken(),
    role: getRole(),
    user: ((): UserProfile | null => {
      const raw = getUserRaw()
      if (!raw) return null
      try {
        return JSON.parse(raw) as UserProfile
      } catch {
        return null
      }
    })(),
  }),
  actions: {
    async login(payload: LoginPayload) {
      const data = await loginApi(payload)
      this.token = data.token
      this.user = data.user_info
      this.role = data.user_info.role
      setToken(data.token)
      setRole(data.user_info.role)
      setUserRaw(JSON.stringify(data.user_info))
    },
    async fetchMe() {
      const data = await meApi()
      this.user = data
      this.role = data.role
      setRole(data.role)
      setUserRaw(JSON.stringify(data))
      return data
    },
    logoutLocal() {
      this.token = ''
      this.role = ''
      this.user = null
      clearAuthStorage()
    },
  },
})
