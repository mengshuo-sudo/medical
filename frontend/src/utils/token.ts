const TOKEN_KEY = 'token'
const USER_KEY = 'user'
const ROLE_KEY = 'role'

export function getToken(): string {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getRole(): string {
  return localStorage.getItem(ROLE_KEY) || ''
}

export function setRole(role: string) {
  localStorage.setItem(ROLE_KEY, role)
}

export function removeRole() {
  localStorage.removeItem(ROLE_KEY)
}

export function getUserRaw(): string {
  return localStorage.getItem(USER_KEY) || ''
}

export function setUserRaw(raw: string) {
  localStorage.setItem(USER_KEY, raw)
}

export function removeUserRaw() {
  localStorage.removeItem(USER_KEY)
}

export function clearAuthStorage() {
  removeToken()
  removeRole()
  removeUserRaw()
}
