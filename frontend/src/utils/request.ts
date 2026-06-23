import axios, { type AxiosRequestConfig, type AxiosResponse } from 'axios'
import { ElLoading, ElMessage } from 'element-plus'
import router from '@/router'
import { clearAuthStorage, getToken } from './token'
import type { ApiResponse } from '@/api/types'

export type RequestConfig = AxiosRequestConfig & {
  showLoading?: boolean
  skipAuth?: boolean
}

function getRequestKey(config: AxiosRequestConfig) {
  const method = (config.method || 'get').toLowerCase()
  const url = config.url || ''
  const params = config.params ? JSON.stringify(config.params) : ''
  const data = config.data ? JSON.stringify(config.data) : ''
  return [method, url, params, data].join('&')
}

const pendingMap = new Map<string, AbortController>()

function addPending(config: AxiosRequestConfig) {
  const key = getRequestKey(config)
  if (pendingMap.has(key)) {
    pendingMap.get(key)?.abort()
    pendingMap.delete(key)
  }
  const controller = new AbortController()
  config.signal = controller.signal
  pendingMap.set(key, controller)
}

function removePending(config: AxiosRequestConfig) {
  const key = getRequestKey(config)
  pendingMap.delete(key)
}

let loadingCount = 0
let loadingInstance: ReturnType<typeof ElLoading.service> | null = null

function startLoading() {
  if (loadingCount === 0) {
    loadingInstance = ElLoading.service({ fullscreen: true })
  }
  loadingCount += 1
}

function endLoading() {
  loadingCount -= 1
  if (loadingCount <= 0) {
    loadingCount = 0
    loadingInstance?.close()
    loadingInstance = null
  }
}

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
})

service.interceptors.request.use(
  (config: any) => {
    const cfg = config as RequestConfig
    addPending(cfg)
    if (cfg.showLoading !== false) startLoading()

    if (!cfg.skipAuth) {
      const token = getToken()
      if (token) {
        cfg.headers = cfg.headers || {}
        ;(cfg.headers as any).Authorization = `Bearer ${token}`
      }
    }
    return cfg as any
  },
  (error) => Promise.reject(error),
)

service.interceptors.response.use(
  (response: AxiosResponse) => {
    removePending(response.config)
    const cfg = response.config as RequestConfig
    if (cfg.showLoading !== false) endLoading()

    if (cfg.responseType === 'blob') {
      return response.data
    }

    const payload = response.data as ApiResponse<unknown>
    const code = payload?.code
    if (code === 0) return payload.data as any

    if (code === 401) {
      clearAuthStorage()
      ElMessage.error(payload?.msg || '登录失效')
      const redirect = router.currentRoute.value.fullPath
      if (router.currentRoute.value.path !== '/login') {
        router.replace({ path: '/login', query: { redirect } })
      }
      return Promise.reject(new Error(payload?.msg || '401'))
    }

    if (code === 1) {
      ElMessage.error(payload?.msg || '业务错误')
      return Promise.reject(new Error(payload?.msg || '1'))
    }

    ElMessage.error(payload?.msg || '服务异常')
    return Promise.reject(new Error(payload?.msg || '2'))
  },
  (error) => {
    const cfg = (error?.config || {}) as RequestConfig
    removePending(cfg)
    if (cfg.showLoading !== false) endLoading()
    if (axios.isCancel?.(error) || error?.code === 'ERR_CANCELED') {
      return Promise.reject(error)
    }
    ElMessage.error('网络异常')
    return Promise.reject(error)
  },
)

export default service

export const http = {
  get<T>(url: string, config?: RequestConfig) {
    return service.get<any, T>(url, config)
  },
  post<T>(url: string, data?: any, config?: RequestConfig) {
    return service.post<any, T>(url, data, config)
  },
  put<T>(url: string, data?: any, config?: RequestConfig) {
    return service.put<any, T>(url, data, config)
  },
  delete<T>(url: string, config?: RequestConfig) {
    return service.delete<any, T>(url, config)
  },
}

export async function downloadFile(
  url: string,
  params: Record<string, any> = {},
  filename = 'download',
) {
  const blob = (await service.get(url, { params, responseType: 'blob' })) as Blob
  const objectUrl = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = objectUrl
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(objectUrl)
}

export async function downloadExcel(
  url: string,
  params: Record<string, any> = {},
  filename = 'export.xlsx',
) {
  return downloadFile(url, params, filename)
}
