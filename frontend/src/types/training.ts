export type CourseFormat = 'self_paced' | 'instructor_led' | 'workshop' | 'blended'
export type CourseLevel = 'beginner' | 'intermediate' | 'advanced'
export type EnrollmentStatus = 'enrolled' | 'in_progress' | 'completed' | 'dropped'

export interface TrainingCourseRecord {
  id: string
  title: string
  code: string
  description: string
  category: string
  course_format: CourseFormat
  level: CourseLevel
  duration_hours: string | number
  instructor_name: string
  delivery_url: string
  resource_urls: string[]
  session_date: string | null
  target_proficiency: number
  target_skills: string[]
  target_skill_names: string[]
  is_active: boolean
  enrollment_count: number
  completed_count: number
}

export interface TrainingStats {
  total_courses: number
  active_courses: number
  total_enrollments: number
  completed_enrollments: number
  completion_rate: number
  average_rating: number
  average_effectiveness: number
  upcoming_sessions: Array<{
    id: string
    code: string
    title: string
    instructor_name: string
    session_date: string
    course_format: string
  }>
  course_breakdown: Array<{
    course_id: string
    code: string
    title: string
    enrollments: number
    completed: number
  }>
}

export interface TrainingEnrollmentRecord {
  id: string
  course: string
  course_code: string
  course_title: string
  employee: string
  employee_name: string
  status: EnrollmentStatus
  progress_percentage: number
  completed_at: string | null
  created_at: string
}

export interface CourseRecommendation {
  course_id: string
  code: string
  title: string
  category: string
  level: string
  duration_hours: number
  relevance_score: number
  priority_label: string
  addressed_gaps: string[]
  rationale: string
}
