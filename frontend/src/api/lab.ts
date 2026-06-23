import { downloadExcel, http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type LabOut = {
  id: number
  medical_id: number
  patient_id?: number | null
  patient_name: string
  doctor_id?: number | null
  doctor_name: string
  visit_date?: string | null
  check_item: string
  result: string
  check_doctor: string
  check_time: string
  create_time: string
  update_time: string
}

export type LabQuery = PageQuery & {
  medical_id?: number
  patient_name?: string
  check_time?: string
}

export type LabCreate = {
  medical_id: number
  check_item: string
  result: string
  check_doctor: string
  check_time: string
}

export type LabUpdate = Partial<Omit<LabCreate, 'medical_id'>> & {
  medical_id?: number
}

export type LabReport = {
  check: LabOut
}

type BackendLabQuery = {
  page: number
  page_size: number
  medical_id?: number
  patient_name?: string
  check_time?: string
}

function toBackendQuery(params: LabQuery): BackendLabQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    medical_id: params.medical_id,
    patient_name: params.patient_name,
    check_time: params.check_time,
  }
}

export async function getLabPage(params: LabQuery): Promise<PageResult<LabOut>> {
  const data = await http.get<BackendPageResult<LabOut>>('/check', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
}

export function createLab(data: LabCreate) {
  return http.post<LabOut>('/check', data)
}

export function updateLab(labId: number, data: LabUpdate) {
  return http.put<LabOut>(`/check/${labId}`, data)
}

export function getLabReport(labId: number) {
  return http.get<LabReport>(`/check/report/${labId}`)
}

export function exportLabByMedical(medicalId: number, filename = `lab_${medicalId}.xlsx`) {
  return downloadExcel(`/check/export/${medicalId}`, {}, filename)
}
