import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export const TOKEN_STORAGE_KEYS = {
  access: 'skillsync_access_token',
  refresh: 'skillsync_refresh_token',
  user: 'skillsync_auth_user',
} as const

export const apiClient = axios.create({
  baseURL: apiBaseUrl,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
})

apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEYS.access)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

interface RetryConfig extends InternalAxiosRequestConfig {
  _retry?: boolean
}

let refreshPromise: Promise<string | null> | null = null

async function refreshAccessToken(): Promise<string | null> {
  const refresh = localStorage.getItem(TOKEN_STORAGE_KEYS.refresh)
  if (!refresh) return null
  try {
    const resp = await axios.post(`${apiBaseUrl}/auth/refresh/`, { refresh })
    const { access, refresh: nextRefresh } = resp.data as { access: string; refresh?: string }
    localStorage.setItem(TOKEN_STORAGE_KEYS.access, access)
    if (nextRefresh) {
      localStorage.setItem(TOKEN_STORAGE_KEYS.refresh, nextRefresh)
    }
    return access
  } catch {
    localStorage.removeItem(TOKEN_STORAGE_KEYS.access)
    localStorage.removeItem(TOKEN_STORAGE_KEYS.refresh)
    localStorage.removeItem(TOKEN_STORAGE_KEYS.user)
    return null
  }
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as RetryConfig | undefined
    if (
      error.response?.status === 401 &&
      original &&
      !original._retry &&
      !original.url?.includes('/auth/login/') &&
      !original.url?.includes('/auth/refresh/')
    ) {
      original._retry = true
      if (!refreshPromise) {
        refreshPromise = refreshAccessToken().finally(() => {
          refreshPromise = null
        })
      }
      const newAccess = await refreshPromise
      if (newAccess) {
        original.headers.Authorization = `Bearer ${newAccess}`
        return apiClient(original)
      }
    }
    return Promise.reject(error)
  },
)
