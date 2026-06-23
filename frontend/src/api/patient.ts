import { downloadExcel, http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type PatientOut = {
  id: number
  name: string
  age: number
  gender: string
  id_card: string
  phone: string
  address: string
  responsible_doctor_id: number | null
  responsible_doctor_name: string | null
  responsible_doctor_department: string | null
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

export type PatientQuery = PageQuery & {
  keyword?: string
  name?: string
  phone?: string
  id_card?: string
}

export type PatientPageResult = PageResult<PatientOut>

export type PatientCreate = {
  name: string
  age: number
  gender: string
  id_card: string
  phone: string
  address: string
  responsible_doctor_id?: number | null
}

export type PatientUpdate = Partial<PatientCreate>

export type PatientHistoryUpsert = {
  patient_id: number
  allergy: string
  past_illness: string
}

type BackendPatientQuery = {
  page: number
  page_size: number
  keyword?: string
  name?: string
  phone?: string
  id_card?: string
}

function toBackendQuery(params: PatientQuery): BackendPatientQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    keyword: params.keyword,
    name: params.name,
    phone: params.phone,
    id_card: params.id_card,
  }
}

export async function getPatientPage(params: PatientQuery): Promise<PatientPageResult> {
  const data = await http.get<BackendPageResult<PatientOut>>('/patient', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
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

export function exportPatients(
  params: Omit<PatientQuery, 'page' | 'pageSize'>,
  filename = 'patients.xlsx',
) {
  return downloadExcel('/patient/export', params, filename)
}
