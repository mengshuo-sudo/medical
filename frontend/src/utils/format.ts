import dayjs from 'dayjs'

export function formatDate(value?: string | number | Date, fmt = 'YYYY-MM-DD') {
  if (!value) return ''
  return dayjs(value).format(fmt)
}

export function formatDateTime(value?: string | number | Date) {
  return formatDate(value, 'YYYY-MM-DD HH:mm')
}

export function formatMoney(value?: number | string) {
  const n = typeof value === 'string' ? Number(value) : value
  if (n == null || Number.isNaN(n)) return ''
  return n.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}
