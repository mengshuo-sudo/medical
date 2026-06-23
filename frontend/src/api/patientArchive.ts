import { downloadFile, http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type PatientHistoryCaseOut = {
  id: number
  patient_id: number
  visit_date: string
  hospital: string
  department: string
  doctor_name: string
  diagnosis: string
  treatment: string
  medicine: string
  note: string
  create_time: string
  update_time: string
}

export type PatientHistoryCaseCreate = {
  patient_id: number
  visit_date: string
  hospital: string
  department: string
  doctor_name: string
  diagnosis: string
  treatment: string
  medicine: string
  note: string
}

export type PatientHistoryCaseUpdate = Partial<Omit<PatientHistoryCaseCreate, 'patient_id'>>

export type PatientHistoryCaseQuery = PageQuery & {
  patient_id: number
  keyword?: string
}

export type PatientHistoryCasePageResult = PageResult<PatientHistoryCaseOut>

export type PatientHistoryFileOut = {
  id: number
  patient_id: number
  original_name: string
  content_type: string
  size: number
  category: string
  remark: string
  create_time: string
  update_time: string
}

type BackendPatientHistoryCaseQuery = {
  patient_id: number
  page: number
  page_size: number
  keyword?: string
}

function toBackendQuery(params: PatientHistoryCaseQuery): BackendPatientHistoryCaseQuery {
  return {
    patient_id: params.patient_id,
    page: params.page,
    page_size: params.pageSize,
    keyword: params.keyword,
  }
}

export async function getPatientHistoryCasePage(
  params: PatientHistoryCaseQuery,
): Promise<PatientHistoryCasePageResult> {
  const data = await http.get<BackendPageResult<PatientHistoryCaseOut>>('/patient/history-case', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
}

export function createPatientHistoryCase(data: PatientHistoryCaseCreate) {
  return http.post<PatientHistoryCaseOut>('/patient/history-case', data)
}

export function updatePatientHistoryCase(caseId: number, data: PatientHistoryCaseUpdate) {
  return http.put<PatientHistoryCaseOut>(`/patient/history-case/${caseId}`, data)
}

export function deletePatientHistoryCase(caseId: number) {
  return http.delete<void>(`/patient/history-case/${caseId}`)
}

export function listPatientHistoryFiles(patientId: number) {
  return http.get<PatientHistoryFileOut[]>('/patient/history-file', { params: { patient_id: patientId } })
}

export async function uploadPatientHistoryFile(opts: {
  patient_id: number
  file: File
  category?: string
  remark?: string
}) {
  const form = new FormData()
  form.append('patient_id', String(opts.patient_id))
  form.append('category', opts.category || '')
  form.append('remark', opts.remark || '')
  form.append('file', opts.file)
  return http.post<PatientHistoryFileOut>('/patient/history-file', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function deletePatientHistoryFile(fileId: number) {
  return http.delete<void>(`/patient/history-file/${fileId}`)
}

export function downloadPatientHistoryFile(fileId: number, filename: string) {
  return downloadFile(`/patient/history-file/${fileId}/download`, {}, filename)
}
