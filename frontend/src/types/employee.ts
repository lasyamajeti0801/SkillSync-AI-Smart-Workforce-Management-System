export type EmploymentStatus = 'active' | 'on_leave' | 'probation' | 'inactive'
export type WorkMode = 'remote' | 'hybrid' | 'onsite'

export interface EmployeeProfile {
  id: string
  bio: string
  phone: string
  location: string
  highest_qualification: string
  education_summary: string
  linkedin_url: string
  portfolio_url: string
  preferred_work_mode: WorkMode
  career_goal: string
}

export interface EmploymentHistoryEntry {
  id: string
  company_name: string
  role_title: string
  start_date: string
  end_date: string | null
  is_current: boolean
  summary: string
}

export interface EmployeeRecord {
  id: string
  employee_code: string
  first_name: string
  last_name: string
  full_name: string
  email: string
  job_title: string
  department: string | null
  department_name: string | null
  team: string | null
  team_name: string | null
  branch: string | null
  branch_name: string | null
  manager: string | null
  manager_name: string | null
  employment_status: EmploymentStatus
  hire_date: string | null
  years_of_experience: string | number
  availability_percentage: number
  profile?: EmployeeProfile
  employment_history?: EmploymentHistoryEntry[]
}

export interface DepartmentRecord {
  id: string
  name: string
  code: string
  description: string
  parent: string | null
  manager: string | null
  manager_name?: string | null
  employee_count?: number
}

export interface TeamRecord {
  id: string
  name: string
  department: string
  department_name?: string
  lead: string | null
  lead_name?: string | null
  description: string
  member_count?: number
}

export interface EmployeePayload {
  first_name: string
  last_name: string
  email: string
  job_title: string
  department?: string | null
  branch?: string | null
  employment_status: EmploymentStatus
  years_of_experience: number
  availability_percentage: number
  profile?: Partial<EmployeeProfile>
}
