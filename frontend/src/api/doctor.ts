import { http, type RequestConfig } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type DoctorOut = {
  id: number
  real_name: string
  department: string
  title: string
  phone: string
  work_year: number
  has_account: boolean
  account_status?: 'enabled' | 'disabled' | null
  account_user_id?: number | null
  create_time: string
  update_time: string
}

export type DoctorQuery = PageQuery & {
  keyword?: string
  real_name?: string
  department?: string
  title?: string
}

export type DoctorPageResult = PageResult<DoctorOut>

export type DoctorCreate = {
  real_name: string
  department: string
  title: string
  phone: string
  work_year: number
}

export type DoctorUpdate = Partial<DoctorCreate>

type BackendDoctorQuery = {
  page: number
  page_size: number
  keyword?: string
  real_name?: string
  department?: string
  title?: string
}

function toBackendDoctorQuery(params: DoctorQuery): BackendDoctorQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    keyword: params.keyword,
    real_name: params.real_name,
    department: params.department,
    title: params.title,
  }
}

export async function getDoctorPage(params: DoctorQuery): Promise<DoctorPageResult> {
  const data = await http.get<BackendPageResult<DoctorOut>>('/doctor', {
    params: toBackendDoctorQuery(params),
  })
  return normalizePageResult(data)
}

export function getMyDoctorProfile() {
  return http.get<DoctorOut>('/doctor/me')
}

export function createDoctor(data: DoctorCreate) {
  return http.post<DoctorOut>('/doctor', data)
}

export function updateDoctor(doctorId: number, data: DoctorUpdate) {
  return http.put<DoctorOut>(`/doctor/${doctorId}`, data)
}

export function deleteDoctor(doctorId: number) {
  return http.delete<void>(`/doctor/${doctorId}`)
}

export function disableDoctorAccount(doctorId: number) {
  return http.post<DoctorOut>(`/doctor/${doctorId}/disable`)
}

export function enableDoctorAccount(doctorId: number) {
  return http.post<DoctorOut>(`/doctor/${doctorId}/enable`)
}

export function unbindDoctorAccount(doctorId: number) {
  return http.post<DoctorOut>(`/doctor/${doctorId}/unbind`)
}

export type ScheduleOut = {
  id: number
  doctor_id: number
  doctor_name: string
  doctor_department: string
  doctor_title: string
  duty_date: string
  duty_period: string
  room: string
  create_time: string
  update_time: string
}

export type ScheduleQuery = PageQuery & {
  doctor_id?: number
  duty_date?: string
  department?: string
}

export type SchedulePageResult = PageResult<ScheduleOut>

export type ScheduleCreate = {
  doctor_id: number
  duty_date: string
  duty_period: string
  room: string
}

export type ScheduleUpdate = Partial<ScheduleCreate>

type BackendScheduleQuery = {
  page: number
  page_size: number
  doctor_id?: number
  duty_date?: string
  department?: string
}

function toBackendScheduleQuery(params: ScheduleQuery): BackendScheduleQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    doctor_id: params.doctor_id,
    duty_date: params.duty_date,
    department: params.department,
  }
}

export async function getSchedulePage(
  params: ScheduleQuery,
  config?: RequestConfig,
): Promise<SchedulePageResult> {
  const data = await http.get<BackendPageResult<ScheduleOut>>('/schedule', {
    ...config,
    params: toBackendScheduleQuery(params),
  })
  return normalizePageResult(data)
}

export async function getMySchedulePage(
  params: Omit<ScheduleQuery, 'doctor_id' | 'department'>,
  config?: RequestConfig,
): Promise<SchedulePageResult> {
  const data = await http.get<BackendPageResult<ScheduleOut>>('/schedule/my', {
    ...config,
    params: {
      page: params.page,
      page_size: params.pageSize,
      duty_date: params.duty_date,
    },
  })
  return normalizePageResult(data)
}

export function createSchedule(data: ScheduleCreate) {
  return http.post<ScheduleOut>('/schedule', data)
}

export function updateSchedule(scheduleId: number, data: ScheduleUpdate) {
  return http.put<ScheduleOut>(`/schedule/${scheduleId}`, data)
}

export function deleteSchedule(scheduleId: number) {
  return http.delete<void>(`/schedule/${scheduleId}`)
}
