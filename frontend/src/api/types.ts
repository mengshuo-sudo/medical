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
