import { http } from '@/utils/request'

export type LoginPayload = {
  username: string
  password: string
}

export type RegisterPayload = {
  username: string
  password: string
  real_name: string
  phone: string
  role?: 'doctor' | 'admin'
}

export type UserProfile = {
  id: number
  username: string
  real_name: string
  role: string
  phone: string
  status?: string
  doctor_id?: number | null
}

export type LoginResult = {
  token: string
  user_info: UserProfile
}

export function loginApi(data: LoginPayload) {
  return http.post<LoginResult>('/auth/login', data, { skipAuth: true })
}

export function registerApi(data: RegisterPayload) {
  return http.post<UserProfile>('/auth/register', data, { skipAuth: true })
}

export function logoutApi() {
  return http.post<void>('/auth/logout')
}

export function meApi() {
  return http.get<UserProfile>('/auth/me')
}
