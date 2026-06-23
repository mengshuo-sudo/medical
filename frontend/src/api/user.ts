import { http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type DoctorProfileInfo = {
  id: number
  department: string
  title: string
  work_year: number
}

export type UserOut = {
  id: number
  username: string
  real_name: string
  role: string
  phone: string
  status: string
  doctor_id?: number | null
  create_time: string
  update_time: string
}

export type UserProfileDetail = UserOut & {
  doctor_profile?: DoctorProfileInfo | null
}

export type UserQuery = PageQuery & {
  keyword?: string
  role?: string
}

export type UserCreate = {
  username: string
  password: string
  real_name: string
  role: 'admin' | 'doctor'
  phone: string
}

export type UserUpdate = Partial<UserCreate>

export type ProfileUpdatePayload = {
  real_name: string
  phone: string
}

export type ChangePasswordPayload = {
  old_password: string
  new_password: string
  confirm_password: string
}

type BackendUserQuery = {
  page: number
  page_size: number
  keyword?: string
  role?: string
}

function toBackendQuery(params: UserQuery): BackendUserQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    keyword: params.keyword,
    role: params.role,
  }
}

export async function getUserPage(params: UserQuery): Promise<PageResult<UserOut>> {
  const data = await http.get<BackendPageResult<UserOut>>('/user', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
}

export function getMyProfile() {
  return http.get<UserProfileDetail>('/user/profile')
}

export function updateMyProfile(data: ProfileUpdatePayload) {
  return http.put<UserProfileDetail>('/user/profile', data)
}

export function changeMyPassword(data: ChangePasswordPayload) {
  return http.post<void>('/user/change-password', data)
}

export function createUser(data: UserCreate) {
  return http.post<UserOut>('/user', data)
}

export function updateUser(userId: number, data: UserUpdate) {
  return http.put<UserOut>(`/user/${userId}`, data)
}

export function deleteUser(userId: number) {
  return http.delete<void>(`/user/${userId}`)
}
