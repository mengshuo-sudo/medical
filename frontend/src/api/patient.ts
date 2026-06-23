import { downloadExcel, http } from '@/utils/request'

export type PatientOut = {
  id: number
  name: string
  age: number
  gender: string
  id_card: string
  phone: string
  address: string
  create_time: string
  update_time: string
}

export type PatientHistoryOut = {
  id: number
  patient_id: number
  allergy: string
  past_illness: string
  create_time: string
  update_time: string
}

export type PatientDetail = {
  patient: PatientOut
  history: PatientHistoryOut | null
}

export type PatientQuery = {
  page: number
  page_size: number
  keyword?: string
  name?: string
  phone?: string
  id_card?: string
}

export type PatientPageResult = {
  list: PatientOut[]
  total: number
  page: number
  page_size: number
}

export type PatientCreate = {
  name: string
  age: number
  gender: string
  id_card: string
  phone: string
  address: string
}

export type PatientUpdate = Partial<PatientCreate>

export type PatientHistoryUpsert = {
  patient_id: number
  allergy: string
  past_illness: string
}

export function getPatientPage(params: PatientQuery) {
  return http.get<PatientPageResult>('/patient', { params })
}

export function getPatientDetail(patientId: number) {
  return http.get<PatientDetail>(`/patient/${patientId}`)
}

export function createPatient(data: PatientCreate) {
  return http.post<PatientOut>('/patient', data)
}

export function updatePatient(patientId: number, data: PatientUpdate) {
  return http.put<PatientOut>(`/patient/${patientId}`, data)
}

export function deletePatient(patientId: number) {
  return http.delete<void>(`/patient/${patientId}`)
}

export function upsertPatientHistory(data: PatientHistoryUpsert) {
  return http.post<PatientHistoryOut>('/patient/history', data)
}

export function exportPatients(params: Omit<PatientQuery, 'page' | 'page_size'>, filename = 'patients.xlsx') {
  return downloadExcel('/patient/export', params, filename)
}
