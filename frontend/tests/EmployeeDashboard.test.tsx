import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { employeeService } from '@/services/employeeService'
import { EmployeeDashboard } from '@/dashboards/EmployeeDashboard'

describe('EmployeeDashboard', () => {
  it('renders employee profile, history, and saves career goal updates', async () => {
    const record = {
      id: 'e1',
      employee_code: 'EMP-0007',
      first_name: 'Kiran',
      last_name: 'Rao',
      full_name: 'Kiran Rao',
      email: 'kiran@acme.io',
      job_title: 'NLP Engineer',
      department: 'd1',
      department_name: 'Applied AI',
      team: null,
      team_name: null,
      branch: null,
      branch_name: null,
      manager: null,
      manager_name: 'Maya Lin',
      employment_status: 'active' as const,
      hire_date: null,
      years_of_experience: '4.0',
      availability_percentage: 90,
      profile: {
        id: 'p1',
        bio: '',
        phone: '',
        location: 'Remote',
        highest_qualification: 'M.Tech AI',
        education_summary: '',
        linkedin_url: '',
        portfolio_url: '',
        preferred_work_mode: 'hybrid' as const,
        career_goal: 'Staff ML Engineer',
      },
      employment_history: [
        {
          id: 'h1',
          company_name: 'OpenLabs',
          role_title: 'Data Scientist',
          start_date: '2022-01-01',
          end_date: '2024-06-01',
          is_current: false,
          summary: 'Built NLP extractors',
        },
      ],
    }

    vi.spyOn(employeeService, 'getMe').mockResolvedValueOnce(record)
    const updateSpy = vi.spyOn(employeeService, 'updateMe').mockResolvedValueOnce(record)

    render(<EmployeeDashboard />)

    await waitFor(() => {
      expect(screen.getByText('Kiran Rao')).toBeInTheDocument()
      expect(screen.getByText('OpenLabs · 2022-01-01 – 2024-06-01')).toBeInTheDocument()
    })

    fireEvent.change(screen.getByLabelText('Career Goal'), {
      target: { value: 'Principal AI Architect' },
    })
    fireEvent.click(screen.getByRole('button', { name: 'Save Preferences' }))

    await waitFor(() => {
      expect(updateSpy).toHaveBeenCalledTimes(1)
      expect(screen.getByText('Profile preferences updated.')).toBeInTheDocument()
    })
  })
})
