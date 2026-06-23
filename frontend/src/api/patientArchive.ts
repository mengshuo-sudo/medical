import { downloadFile, http } from '@/utils/request'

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

export type PatientHistoryCaseQuery = {
  patient_id: number
  page: number
  page_size: number
  keyword?: string
}

export type PatientHistoryCasePageResult = {
  list: PatientHistoryCaseOut[]
  total: number
  page: number
  page_size: number
}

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

export function getPatientHistoryCasePage(params: PatientHistoryCaseQuery) {
  return http.get<PatientHistoryCasePageResult>('/patient/history-case', { params })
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

