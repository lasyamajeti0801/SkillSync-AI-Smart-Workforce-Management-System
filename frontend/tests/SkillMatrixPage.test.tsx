import { describe, expect, it, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { skillService } from '@/services/skillService'
import { employeeService } from '@/services/employeeService'
import { SkillMatrixPage } from '@/pages/SkillMatrixPage'

describe('SkillMatrixPage', () => {
  it('renders heatmap matrix cells for employees and skills', async () => {
    vi.spyOn(skillService, 'getMatrix').mockResolvedValueOnce({
      skills: [{ id: 's1', name: 'PyTorch', skill_type: 'technical' }],
      rows: [
        {
          employee_id: 'e1',
          employee_code: 'EMP-0001',
          employee_name: 'Ava Lin',
          department_name: 'AI',
          levels: { s1: 5 },
        },
      ],
    })
    vi.spyOn(employeeService, 'listDepartments').mockResolvedValueOnce({
      count: 0,
      next: null,
      previous: null,
      results: [],
    })

    render(<SkillMatrixPage />)

    await waitFor(() => {
      expect(screen.getByText('PyTorch')).toBeInTheDocument()
      expect(screen.getByText('Ava Lin')).toBeInTheDocument()
      expect(screen.getByText('L5')).toBeInTheDocument()
    })
  })
})
