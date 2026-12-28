// Tokens are kept in localStorage, so the user stays logged in after a page refresh.
const ACCESS = 'accessToken'
const REFRESH = 'refreshToken'
const EMAIL = 'email'

export const getAccessToken = () => localStorage.getItem(ACCESS)
export const getRefreshToken = () => localStorage.getItem(REFRESH)
export const getEmail = () => localStorage.getItem(EMAIL)

export const saveAccessToken = (access) => localStorage.setItem(ACCESS, access)

export function saveLogin({ access, refresh, email }) {
  saveAccessToken(access)
  localStorage.setItem(REFRESH, refresh)
  localStorage.setItem(EMAIL, email)
}

export function clearLogin() {
  for (const key of [ACCESS, REFRESH, EMAIL]) {
    localStorage.removeItem(key)
  }
}
