import { apiClient } from '@/services/api'
import type { PaginatedResponse } from '@/services/employeeService'
import type { ProjectPriority, ProjectRecord, ProjectStatus } from '@/types/project'

export const projectService = {
  async list(params?: Record<string, string | undefined>) {
    const resp = await apiClient.get<PaginatedResponse<ProjectRecord>>('/projects/', { params })
    return resp.data
  },
  async create(payload: {
    name: string
    code: string
    description?: string
    status?: ProjectStatus
    priority?: ProjectPriority
    deadline?: string | null
  }) {
    const resp = await apiClient.post<ProjectRecord>('/projects/', payload)
    return resp.data
  },
  async addRequirement(
    projectId: string,
    payload: { skill: string; minimum_proficiency: number; required_headcount: number },
  ) {
    const resp = await apiClient.post(`/projects/${projectId}/requirements/`, payload)
    return resp.data
  },
  async getRecommendations(projectId: string) {
    const resp = await apiClient.get<{
      project_id: string
      recommendations: Array<{
        employee_id: string
        employee_name: string
        employee_code: string
        job_title: string
        availability_percentage: number
        match_score: number
        skill_match_score: number
        semantic_score: number
        experience_score: number
        availability_score: number
        matched_skills: string[]
        missing_skills: string[]
        rationale: string
      }>
    }>(`/projects/${projectId}/recommendations/`)
    return resp.data
  },
  async proposeAllocation(
    projectId: string,
    payload: { employee: string; allocation_percentage: number; role_on_project?: string },
  ) {
    const resp = await apiClient.post(`/projects/${projectId}/propose-allocation/`, payload)
    return resp.data
  },
  async decideAllocation(assignmentId: string, decision: 'approve' | 'reject') {
    const resp = await apiClient.post(`/projects/allocations/${assignmentId}/decide/`, { decision })
    return resp.data
  },
}
