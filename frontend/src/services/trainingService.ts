import { apiClient } from '@/services/api'
import type { PaginatedResponse } from '@/services/employeeService'
import type {
  CourseFormat,
  CourseLevel,
  CourseRecommendation,
  TrainingCourseRecord,
  TrainingEnrollmentRecord,
  TrainingStats,
} from '@/types/training'

export const trainingService = {
  async listCourses(params?: Record<string, string | undefined>) {
    const resp = await apiClient.get<PaginatedResponse<TrainingCourseRecord>>('/training/courses/', {
      params,
    })
    return resp.data
  },
  async createCourse(payload: {
    title: string
    code: string
    description?: string
    category?: string
    course_format?: CourseFormat
    level?: CourseLevel
    duration_hours?: number
    instructor_name?: string
    session_date?: string | null
    target_proficiency?: number
  }) {
    const resp = await apiClient.post<TrainingCourseRecord>('/training/courses/', payload)
    return resp.data
  },
  async getStats() {
    const resp = await apiClient.get<TrainingStats>('/training/courses/stats/')
    return resp.data
  },
  async getCalendar() {
    const resp = await apiClient.get<{ sessions: TrainingCourseRecord[] }>('/training/calendar/')
    return resp.data
  },
  async listEnrollments() {
    const resp = await apiClient.get<PaginatedResponse<TrainingEnrollmentRecord>>(
      '/training/enrollments/',
    )
    return resp.data
  },
  async enroll(courseId: string, employeeId?: string) {
    const resp = await apiClient.post<TrainingEnrollmentRecord>('/training/enrollments/', {
      course: courseId,
      ...(employeeId ? { employee: employeeId } : {}),
    })
    return resp.data
  },
  async updateProgress(enrollmentId: string, progressPercentage: number) {
    const resp = await apiClient.post<TrainingEnrollmentRecord>(
      `/training/enrollments/${enrollmentId}/progress/`,
      { progress_percentage: progressPercentage },
    )
    return resp.data
  },
  async submitFeedback(
    enrollmentId: string,
    payload: { rating: number; effectiveness_score: number; comments?: string },
  ) {
    const resp = await apiClient.post(`/training/enrollments/${enrollmentId}/feedback/`, payload)
    return resp.data
  },
  async getRecommendations() {
    const resp = await apiClient.get<{ recommendations: CourseRecommendation[] }>(
      '/training/recommendations/',
    )
    return resp.data
  },
  async generateLearningPath(targetRole?: string) {
    const resp = await apiClient.post('/training/learning-paths/generate/', {
      target_role: targetRole || 'Senior Engineer',
    })
    return resp.data
  },
}
