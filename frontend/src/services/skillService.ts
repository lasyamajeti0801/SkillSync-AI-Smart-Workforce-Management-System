import { apiClient } from '@/services/api'
import type { PaginatedResponse } from '@/services/employeeService'
import type {
  ProficiencyTier,
  SkillCategory,
  SkillMatrixData,
  SkillRecord,
  SkillType,
} from '@/types/skill'

export const skillService = {
  async listSkills(params?: Record<string, string | undefined>) {
    const resp = await apiClient.get<PaginatedResponse<SkillRecord>>('/skills/', { params })
    return resp.data
  },
  async listCategories() {
    const resp = await apiClient.get<PaginatedResponse<SkillCategory>>('/skills/categories/')
    return resp.data
  },
  async createSkill(payload: {
    name: string
    skill_type: SkillType
    category?: string | null
    description?: string
  }) {
    const resp = await apiClient.post<SkillRecord>('/skills/', payload)
    return resp.data
  },
  async seedDefaults() {
    const resp = await apiClient.post<{ created_skills: number }>('/skills/seed-defaults/')
    return resp.data
  },
  async getProficiencyLevels() {
    const resp = await apiClient.get<{ levels: ProficiencyTier[] }>('/skills/proficiency-levels/')
    return resp.data.levels
  },
  async getMatrix(department?: string) {
    const resp = await apiClient.get<SkillMatrixData>('/skills/matrix/', {
      params: department ? { department } : undefined,
    })
    return resp.data
  },
  async getDepartmentGapReport(targetLevel = 3) {
    const resp = await apiClient.get<{
      benchmark_skills: Record<string, number>
      departments: Array<{
        department_id: string
        department_name: string
        department_code: string
        employee_count: number
        average_gap_score: number
        average_readiness_score: number
        top_missing_competencies: Array<{ skill: string; affected_employees: number }>
      }>
    }>('/skills/gap-reports/department/', { params: { target_level: targetLevel } })
    return resp.data
  },
  async analyzeEmployeeGap(employeeId: string, requiredSkills: Record<string, number>) {
    const resp = await apiClient.post('/skills/gap-analysis/', {
      employee_id: employeeId,
      required_skills: requiredSkills,
    })
    return resp.data
  },
}
