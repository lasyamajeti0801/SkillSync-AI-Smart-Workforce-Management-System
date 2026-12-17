export type SkillType = 'technical' | 'soft' | 'domain'

export interface SkillCategory {
  id: string
  name: string
  slug: string
  description: string
  skill_count: number
}

export interface SkillRecord {
  id: string
  category: string | null
  category_name: string | null
  name: string
  normalized_name: string
  skill_type: SkillType
  description: string
  aliases: string[]
  is_active: boolean
}

export interface ProficiencyTier {
  level: number
  label: string
  description: string
  min_assessment_score: number
}

export interface SkillMatrixData {
  skills: Array<{ id: string; name: string; skill_type: SkillType }>
  rows: Array<{
    employee_id: string
    employee_code: string
    employee_name: string
    department_name: string | null
    levels: Record<string, number>
  }>
}
