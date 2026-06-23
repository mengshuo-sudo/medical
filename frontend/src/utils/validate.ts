export function isPhone(value: string) {
  return /^1\d{10}$/.test(value)
}

export function isIdCard(value: string) {
  return /^\d{17}[\dXx]$/.test(value)
}

export function isMoney(value: string) {
  return /^(?:0|[1-9]\d*)(?:\.\d{1,2})?$/.test(value)
}
