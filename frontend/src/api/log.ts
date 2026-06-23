import { http } from '@/utils/request'
import type { BackendPageResult, PageQuery, PageResult } from './types'
import { normalizePageResult } from './types'

export type LogOut = {
  id: number
  user_id: number
  username: string
  real_name: string
  operate_type: string
  content: string
  operate_time: string
  ip: string
}

export type LogQuery = PageQuery & {
  keyword?: string
  user_id?: number
  operate_type?: string
  start_date?: string
  end_date?: string
}

type BackendLogQuery = {
  page: number
  page_size: number
  keyword?: string
  user_id?: number
  operate_type?: string
  start_date?: string
  end_date?: string
}

function toBackendQuery(params: LogQuery): BackendLogQuery {
  return {
    page: params.page,
    page_size: params.pageSize,
    keyword: params.keyword,
    user_id: params.user_id,
    operate_type: params.operate_type,
    start_date: params.start_date,
    end_date: params.end_date,
  }
}

export async function getLogPage(params: LogQuery): Promise<PageResult<LogOut>> {
  const data = await http.get<BackendPageResult<LogOut>>('/log', {
    params: toBackendQuery(params),
  })
  return normalizePageResult(data)
}
