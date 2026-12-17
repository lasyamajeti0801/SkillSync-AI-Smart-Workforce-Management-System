export type ProjectStatus = 'planning' | 'active' | 'on_hold' | 'completed'
export type ProjectPriority = 'low' | 'medium' | 'high' | 'critical'

export interface ProjectRequirementRecord {
  id: string
  project: string
  skill: string
  skill_name: string
  minimum_proficiency: number
  required_headcount: number
  is_mandatory: boolean
}

export interface ProjectAssignmentRecord {
  id: string
  project: string
  project_code: string
  project_name: string
  employee: string
  employee_name: string
  employee_code: string
  role_on_project: string
  allocation_percentage: number
  status: 'proposed' | 'approved' | 'rejected' | 'completed'
  match_score: number
  explanation?: Record<string, unknown>
}

export interface ProjectRecord {
  id: string
  name: string
  code: string
  description: string
  department: string | null
  department_name: string | null
  manager_name: string | null
  status: ProjectStatus
  priority: ProjectPriority
  start_date: string | null
  deadline: string | null
  progress_percentage: number
  skill_requirements: ProjectRequirementRecord[]
  assignments: ProjectAssignmentRecord[]
}
