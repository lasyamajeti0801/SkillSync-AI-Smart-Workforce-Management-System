import { describe, expect, it, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { skillService } from '@/services/skillService'
import { SkillGapPage } from '@/pages/SkillGapPage'

describe('SkillGapPage', () => {
  it('renders department gap scores and missing competencies', async () => {
    vi.spyOn(skillService, 'getDepartmentGapReport').mockResolvedValueOnce({
      benchmark_skills: { Kubernetes: 3, Python: 3 },
      departments: [
        {
          department_id: 'd1',
          department_name: 'Cloud Infrastructure',
          department_code: 'CLD',
          employee_count: 8,
          average_gap_score: 0.42,
          average_readiness_score: 0.58,
          top_missing_competencies: [{ skill: 'Kubernetes', affected_employees: 5 }],
        },
      ],
    })

    render(<SkillGapPage />)

    await waitFor(() => {
      expect(screen.getByText('Cloud Infrastructure (8 employees)')).toBeInTheDocument()
      expect(screen.getByText('Gap: 42%')).toBeInTheDocument()
      expect(screen.getByText('Kubernetes (5)')).toBeInTheDocument()
    })
  })
})
