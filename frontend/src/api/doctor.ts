import { http } from '@/utils/request'

export type DoctorOut = {
  id: number
  real_name: string
  department: string
  title: string
  phone: string
  work_year: number
  create_time: string
  update_time: string
}

export type DoctorQuery = {
  page: number
  page_size: number
  keyword?: string
  real_name?: string
  department?: string
  title?: string
}

export type DoctorPageResult = {
  list: DoctorOut[]
  total: number
  page: number
  page_size: number
}

export type DoctorCreate = {
  real_name: string
  department: string
  title: string
  phone: string
  work_year: number
}

export type DoctorUpdate = Partial<DoctorCreate>

export function getDoctorPage(params: DoctorQuery) {
  return http.get<DoctorPageResult>('/doctor', { params })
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

export type ScheduleOut = {
  id: number
  doctor_id: number
  duty_date: string
  duty_period: string
  room: string
  create_time: string
  update_time: string
}

export type ScheduleQuery = {
  page: number
  page_size: number
  doctor_id?: number
  duty_date?: string
  department?: string
}

export type SchedulePageResult = {
  list: ScheduleOut[]
  total: number
  page: number
  page_size: number
}

export type ScheduleCreate = {
  doctor_id: number
  duty_date: string
  duty_period: string
  room: string
}

export type ScheduleUpdate = Partial<ScheduleCreate>

export function getSchedulePage(params: ScheduleQuery) {
  return http.get<SchedulePageResult>('/schedule', { params })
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

