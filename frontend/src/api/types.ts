export type ApiResponse<T> = {
  code: number
  msg: string
  data: T
}

export type PageQuery = {
  page: number
  pageSize: number
}

export type PageResult<T> = {
  list: T[]
  total: number
  page: number
  pageSize: number
}

export type Id = number

export type BackendPageQuery = {
  page: number
  page_size: number
}

export type BackendPageResult<T> = {
  list: T[]
  total: number
  page: number
  page_size: number
}

export function toBackendPageQuery(query: PageQuery): BackendPageQuery {
  return {
    page: query.page,
    page_size: query.pageSize,
  }
}

export function normalizePageResult<T>(data: BackendPageResult<T>): PageResult<T> {
  return {
    list: data.list,
    total: data.total,
    page: data.page,
    pageSize: data.page_size,
  }
}
