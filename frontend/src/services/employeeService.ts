import { apiClient } from '@/services/api'
import type { EmployeePayload, EmployeeRecord } from '@/types/employee'

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export const employeeService = {
  async list(params?: Record<string, string | number | undefined>) {
    const resp = await apiClient.get<PaginatedResponse<EmployeeRecord>>('/employees/', { params })
    return resp.data
  },
  async getById(id: string) {
    const resp = await apiClient.get<EmployeeRecord>(`/employees/${id}/`)
    return resp.data
  },
  async create(payload: EmployeePayload) {
    const resp = await apiClient.post<EmployeeRecord>('/employees/', payload)
    return resp.data
  },
  async update(id: string, payload: Partial<EmployeePayload>) {
    const resp = await apiClient.patch<EmployeeRecord>(`/employees/${id}/`, payload)
    return resp.data
  },
  async getMe() {
    const resp = await apiClient.get<EmployeeRecord>('/employees/me/')
    return resp.data
  },
  async updateMe(payload: Record<string, unknown>) {
    const resp = await apiClient.patch<EmployeeRecord>('/employees/me/', payload)
    return resp.data
  },
}
