import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { EmployeeRegistrationForm } from '@/features/employees/EmployeeRegistrationForm'
import { employeeService } from '@/services/employeeService'
import type { EmployeeRecord } from '@/types/employee'

describe('EmployeeRegistrationForm', () => {
  it('submits new employee payload and triggers onSuccess', async () => {
    const mockSaved: EmployeeRecord = {
      id: 'e1',
      employee_code: 'EMP-0001',
      first_name: 'Riya',
      last_name: 'Sharma',
      full_name: 'Riya Sharma',
      email: 'riya@acme.io',
      job_title: 'Cloud Architect',
      department: null,
      department_name: null,
      team: null,
      team_name: null,
      branch: null,
      branch_name: null,
      manager: null,
      manager_name: null,
      employment_status: 'active',
      hire_date: null,
      years_of_experience: '4.5',
      availability_percentage: 100,
    }
    const createSpy = vi.spyOn(employeeService, 'create').mockResolvedValueOnce(mockSaved)
    const onSuccess = vi.fn()

    render(<EmployeeRegistrationForm onSuccess={onSuccess} />)

    fireEvent.change(screen.getByLabelText('First Name'), { target: { value: 'Riya' } })
    fireEvent.change(screen.getByLabelText('Last Name'), { target: { value: 'Sharma' } })
    fireEvent.change(screen.getByLabelText('Work Email'), { target: { value: 'riya@acme.io' } })
    fireEvent.change(screen.getByLabelText('Job Title'), { target: { value: 'Cloud Architect' } })
    fireEvent.click(screen.getByRole('button', { name: 'Register Employee' }))

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledTimes(1)
      expect(onSuccess).toHaveBeenCalledWith(mockSaved)
    })
  })
})
