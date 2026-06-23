import { http } from '@/utils/request'

export type DashboardSummary = {
  patient_total: number
  doctor_total: number
  record_total: number
  unpaid_bill_total: number
  today_visit_total: number
  today_income: number
}

export type StatSeries = {
  x: string[]
  y: number[]
}

export function getDashboardSummary() {
  return http.get<DashboardSummary>('/stat/summary')
}

export function getVisitStat() {
  return http.get<StatSeries>('/stat/visit')
}

export function getDepartmentIncomeStat() {
  return http.get<StatSeries>('/stat/department_income')
}
