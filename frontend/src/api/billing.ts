import { downloadExcel, http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type BillingStatus = '未结算' | '已结算'

export type BillingOut = {
  id: number
  patient_id: number
  patient_name: string
  medical_id: number
  doctor_name: string
  visit_date?: string | null
  register_fee: number
  check_fee: number
  medicine_fee: number
  treat_fee: number
  total_money: number
  status: BillingStatus
  pay_time: string | null
  create_time: string
  update_time: string
}

export type BillingQuery = PageQuery & {
  patient_id?: number
  patient_name?: string
  status?: BillingStatus | string
  pay_time?: string
}

export type BillingCreate = {
  patient_id: number
  medical_id: number
  register_fee: number
  check_fee: number
  medicine_fee: number
  treat_fee: number
}

export type BillingUpdate = Partial<BillingCreate> & {
  status?: BillingStatus | string
}

export type BillingPayRequest = {
  status?: BillingStatus | string
  pay_time?: string | null
}

type BackendBillingQuery = {
  page: number
  page_size: number
  patient_id?: number
  patient_name?: string
  status?: string
  pay_time?: string
}

function toBackendQuery(params: BillingQuery): BackendBillingQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    patient_id: params.patient_id,
    patient_name: params.patient_name,
    status: params.status,
    pay_time: params.pay_time,
  }
}

export async function getBillingPage(params: BillingQuery): Promise<PageResult<BillingOut>> {
  const data = await http.get<BackendPageResult<BillingOut>>('/bill', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
}

export function getBillingDetail(billId: number) {
  return http.get<BillingOut>(`/bill/${billId}`)
}

export function createBilling(data: BillingCreate) {
  return http.post<BillingOut>('/bill', data)
}

export function updateBilling(billId: number, data: BillingUpdate) {
  return http.put<BillingOut>(`/bill/${billId}`, data)
}

export function payBilling(billId: number, data: BillingPayRequest) {
  return http.put<BillingOut>(`/bill/${billId}/pay`, data)
}

export function deleteBilling(billId: number) {
  return http.delete<void>(`/bill/${billId}`)
}

export function exportBilling(
  params: Omit<BillingQuery, 'page' | 'pageSize'>,
  filename = 'billing-report.xlsx',
) {
  return downloadExcel('/bill/export', params, filename)
}
