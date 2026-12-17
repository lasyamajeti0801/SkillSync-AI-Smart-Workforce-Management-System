import { apiClient } from '@/services/api'
import type { PaginatedResponse } from '@/services/employeeService'
import type {
  AssessmentAttemptRecord,
  SkillAssessment,
  StartAttemptResponse,
} from '@/types/assessment'

export const assessmentService = {
  async list() {
    const resp = await apiClient.get<PaginatedResponse<SkillAssessment>>('/assessments/')
    return resp.data
  },
  async startAttempt(assessmentId: string) {
    const resp = await apiClient.post<StartAttemptResponse>(`/assessments/${assessmentId}/start/`)
    return resp.data
  },
  async submitAttempt(assessmentId: string, attemptId: string, answers: Record<string, number>) {
    const resp = await apiClient.post<AssessmentAttemptRecord>(
      `/assessments/${assessmentId}/submit/`,
      { attempt_id: attemptId, answers },
    )
    return resp.data
  },
  async getHistory() {
    const resp = await apiClient.get<PaginatedResponse<AssessmentAttemptRecord>>(
      '/assessments/history/',
    )
    return resp.data
  },
}
