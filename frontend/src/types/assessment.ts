export interface SkillAssessment {
  id: string
  title: string
  skill: string
  skill_name: string
  description: string
  duration_minutes: number
  passing_score_percentage: number
  is_active: boolean
  question_count: number
}

export interface AssessmentQuestionItem {
  id: string
  prompt: string
  options: string[]
  points: number
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  order: number
}

export interface AssessmentAttemptRecord {
  id: string
  assessment: string
  assessment_title: string
  skill_name: string
  employee: string
  started_at: string
  expires_at: string
  submitted_at: string | null
  status: 'in_progress' | 'submitted' | 'expired'
  score_percentage: number
  passed: boolean
}

export interface StartAttemptResponse {
  attempt: AssessmentAttemptRecord
  questions: AssessmentQuestionItem[]
}
