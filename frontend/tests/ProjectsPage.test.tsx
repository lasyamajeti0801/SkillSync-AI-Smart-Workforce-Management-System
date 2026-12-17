import { describe, expect, it, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { projectService } from '@/services/projectService'
import { ProjectsPage } from '@/pages/ProjectsPage'

describe('ProjectsPage', () => {
  it('renders project cards with progress and deadline metadata', async () => {
    vi.spyOn(projectService, 'list').mockResolvedValueOnce({
      count: 1,
      next: null,
      previous: null,
      results: [
        {
          id: 'p1',
          name: 'Workforce AI Pipeline',
          code: 'WFA-01',
          description: 'Semantic matching',
          department: null,
          department_name: 'Engineering',
          manager_name: 'Maya Lin',
          status: 'active',
          priority: 'high',
          start_date: null,
          deadline: '2027-04-15',
          progress_percentage: 65,
          skill_requirements: [],
          assignments: [],
        },
      ],
    })

    render(<ProjectsPage />)

    await waitFor(() => {
      expect(screen.getByText('Workforce AI Pipeline')).toBeInTheDocument()
      expect(screen.getByText('65%')).toBeInTheDocument()
      expect(screen.getByText('high')).toBeInTheDocument()
    })
  })
})
