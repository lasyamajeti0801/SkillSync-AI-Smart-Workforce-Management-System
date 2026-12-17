import { apiClient } from '@/services/api'
import type { DepartmentRecord, EmployeePayload, EmployeeRecord, TeamRecord } from '@/types/employee'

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
  async listDepartments() {
    const resp = await apiClient.get<PaginatedResponse<DepartmentRecord>>('/employees/departments/')
    return resp.data
  },
  async createDepartment(payload: { name: string; code: string; description?: string; manager?: string | null }) {
    const resp = await apiClient.post<DepartmentRecord>('/employees/departments/', payload)
    return resp.data
  },
  async getDepartmentAnalytics() {
    const resp = await apiClient.get<{
      departments: Array<{
        id: string
        name: string
        code: string
        manager_name: string | null
        headcount: number
        avg_experience: number
        avg_availability: number
      }>
    }>('/employees/departments/analytics/')
    return resp.data.departments
  },
  async listTeams() {
    const resp = await apiClient.get<PaginatedResponse<TeamRecord>>('/employees/teams/')
    return resp.data
  },
  async createTeam(payload: { name: string; department: string; description?: string }) {
    const resp = await apiClient.post<TeamRecord>('/employees/teams/', payload)
    return resp.data
  },
  async assignTeamMember(teamId: string, employeeId: string) {
    const resp = await apiClient.post<TeamRecord>(`/employees/teams/${teamId}/assign-member/`, {
      employee_id: employeeId,
    })
    return resp.data
  },
  async getOrgChart() {
    const resp = await apiClient.get<{
      department_tree: Array<{
        id: string
        name: string
        code: string
        manager_name: string | null
        teams: Array<{ id: string; name: string; lead_name: string | null }>
        sub_departments: unknown[]
      }>
      reporting_tree: Array<{
        id: string
        employee_code: string
        full_name: string
        job_title: string
        department_name: string | null
        direct_reports: unknown[]
      }>
    }>('/employees/org-chart/')
    return resp.data
  },
  async importEmployees(file: File) {
    const formData = new FormData()
    formData.append('file', file)
    const resp = await apiClient.post<{
      created_count: number
      skipped_count: number
      errors: Array<{ row: number; email: string; error: string }>
    }>('/employees/import/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return resp.data
  },
  async uploadResume(employeeId: string, file: File) {
    const formData = new FormData()
    formData.append('file', file)
    const resp = await apiClient.post<{
      id: string
      original_filename: string
      parsed_payload: {
        skills: Array<{ name: string; skill_type: string; confidence: number }>
        highest_qualification: string
        estimated_years_experience: number
      }
      verification_status: string
    }>(`/employees/${employeeId}/upload-resume/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return resp.data
  },
  async verifyResume(
    employeeId: string,
    payload: { resume_id: string; skills: string[]; highest_qualification: string },
  ) {
    const resp = await apiClient.post(`/employees/${employeeId}/verify-resume/`, payload)
    return resp.data
  },
}
