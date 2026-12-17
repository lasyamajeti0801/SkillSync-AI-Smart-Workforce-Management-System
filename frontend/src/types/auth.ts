export type UserRole =
  | 'super_admin'
  | 'org_admin'
  | 'hr_manager'
  | 'project_manager'
  | 'employee'
  | 'training_coordinator'

export interface AuthUser {
  id: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  role: UserRole
  organization_id: string | null
  organization_name: string | null
  is_verified: boolean
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface LoginResponse {
  access: string
  refresh: string
  user: AuthUser
}

export interface OrganizationRegisterPayload {
  organization_name: string
  industry?: string
  country?: string
  admin_email: string
  admin_password: string
  admin_first_name: string
  admin_last_name: string
  hq_branch_name?: string
}
