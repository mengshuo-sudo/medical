import { http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type RecordOut = {
  id: number
  patient_id: number
  patient_name: string
  doctor_id: number
  doctor_name: string
  doctor_department: string
  main_complaint: string
  diagnosis: string
  treatment_plan: string
  doctor_advice: string
  visit_date: string
  create_time: string
  update_time: string
  bill_id?: number | null
  total_money?: number | null
  bill_status?: string | null
}

export type RecordQuery = PageQuery & {
  keyword?: string
  patient_id?: number
  patient_name?: string
  doctor_id?: number
  visit_date?: string
}

export type RecordCreate = {
  patient_id: number
  doctor_id: number
  main_complaint: string
  diagnosis: string
  treatment_plan: string
  doctor_advice: string
  visit_date: string
  register_fee: number
  check_fee: number
  medicine_fee: number
  treat_fee: number
}

export type RecordUpdate = Partial<RecordCreate>

export type RecordPrintData = {
  medical: RecordOut
}

type BackendRecordQuery = {
  page: number
  page_size: number
  keyword?: string
  patient_id?: number
  patient_name?: string
  doctor_id?: number
  visit_date?: string
}

function toBackendQuery(params: RecordQuery): BackendRecordQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    keyword: params.keyword,
    patient_id: params.patient_id,
    patient_name: params.patient_name,
    doctor_id: params.doctor_id,
    visit_date: params.visit_date,
  }
}

export async function getRecordPage(params: RecordQuery): Promise<PageResult<RecordOut>> {
  const data = await http.get<BackendPageResult<RecordOut>>('/medical', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
}

export function getRecordDetail(recordId: number) {
  return http.get<RecordOut>(`/medical/${recordId}`)
}

export function createRecord(data: RecordCreate) {
  return http.post<RecordOut>('/medical', data)
}

export function updateRecord(recordId: number, data: RecordUpdate) {
  return http.put<RecordOut>(`/medical/${recordId}`, data)
}

export function deleteRecord(recordId: number) {
  return http.delete<void>(`/medical/${recordId}`)
}

export function getRecordPrintData(recordId: number) {
  return http.get<RecordPrintData>(`/medical/print/${recordId}`)
}
