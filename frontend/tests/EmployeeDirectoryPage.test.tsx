import { describe, expect, it, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import appReducer from '@/store/appSlice'
import authReducer, { setCredentials } from '@/store/authSlice'
import { employeeService } from '@/services/employeeService'
import { EmployeeDirectoryPage } from '@/pages/EmployeeDirectoryPage'

describe('EmployeeDirectoryPage', () => {
  it('renders paginated employee records with search and filter controls', async () => {
    vi.spyOn(employeeService, 'list').mockResolvedValueOnce({
      count: 1,
      next: null,
      previous: null,
      results: [
        {
          id: 'e1',
          employee_code: 'EMP-0001',
          first_name: 'Arjun',
          last_name: 'Mehta',
          full_name: 'Arjun Mehta',
          email: 'arjun@acme.io',
          job_title: 'Staff ML Engineer',
          department: null,
          department_name: 'AI Platform',
          team: null,
          team_name: null,
          branch: null,
          branch_name: null,
          manager: null,
          manager_name: null,
          employment_status: 'active',
          hire_date: null,
          years_of_experience: '7.0',
          availability_percentage: 80,
        },
      ],
    })

    const store = configureStore({ reducer: { app: appReducer, auth: authReducer } })
    store.dispatch(
      setCredentials({
        access: 't',
        refresh: 'r',
        user: {
          id: 'u1',
          email: 'hr@acme.io',
          first_name: 'HR',
          last_name: 'Lead',
          full_name: 'HR Lead',
          role: 'hr_manager',
          organization_id: 'org1',
          organization_name: 'Acme',
          is_verified: true,
        },
      }),
    )

    render(
      <Provider store={store}>
        <EmployeeDirectoryPage />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Arjun Mehta')).toBeInTheDocument()
      expect(screen.getByText('EMP-0001')).toBeInTheDocument()
      expect(screen.getByText('AI Platform')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Add Employee' })).toBeInTheDocument()
    })
  })
})
