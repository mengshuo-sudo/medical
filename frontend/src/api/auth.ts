import { http } from '@/utils/request'

export type LoginPayload = {
  username: string
  password: string
}

export type UserProfile = {
  id: number
  username: string
  real_name: string
  role: string
  phone: string
}

export type LoginResult = {
  token: string
  user_info: UserProfile
}

export function loginApi(data: LoginPayload) {
  return http.post<LoginResult>('/auth/login', data, { skipAuth: true })
}

export function logoutApi() {
  return http.post<void>('/auth/logout')
}

export function meApi() {
  return http.get<UserProfile>('/auth/me')
}
