import { http } from '@/utils/request'

export type MedicalOut = {
  id: number
  patient_id: number
  doctor_id: number
  main_complaint: string
  diagnosis: string
  treatment_plan: string
  doctor_advice: string
  visit_date: string
  create_time: string
  update_time: string
}

export type MedicalQuery = {
  page: number
  page_size: number
  keyword?: string
  patient_id?: number
  patient_name?: string
  doctor_id?: number
  visit_date?: string
}

export type MedicalPageResult = {
  list: MedicalOut[]
  total: number
  page: number
  page_size: number
}

export function getMedicalPage(params: MedicalQuery) {
  return http.get<MedicalPageResult>('/medical', { params })
}

export function getMedicalDetail(medicalId: number) {
  return http.get<MedicalOut>(`/medical/${medicalId}`)
}
