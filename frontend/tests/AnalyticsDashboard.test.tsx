import { render, screen, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { describe, expect, it, vi } from 'vitest'
import authReducer from '@/store/authSlice'
import appReducer from '@/store/appSlice'
import { HRDashboard } from '@/dashboards/HRDashboard'

vi.mock('@/services/api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/services/api')>()
  return {
    ...actual,
    apiClient: {
      ...actual.apiClient,
      get: vi.fn().mockResolvedValue({
        data: {
          organization_name: 'SkillSync Demo',
          total_employees: 42,
          department_count: 4,
          average_utilization_pct: 76.5,
          active_projects: 6,
          training_completion_rate: 84.0,
          total_enrollments: 25,
          certification_summary: { total: 18, verified: 15, pending: 2, expired: 1 },
          department_comparison: [
            {
              department_id: 'd1',
              department_name: 'Engineering',
              headcount: 20,
              utilization_pct: 80,
              avg_proficiency: 4.1,
              active_projects: 4,
            },
          ],
        },
      }),
    },
  }
})

describe('HRDashboard', () => {
  it('displays live workforce metrics and utilization KPIs', async () => {
    const store = configureStore({ reducer: { auth: authReducer, app: appReducer } })
    render(
      <Provider store={store}>
        <HRDashboard />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('HR Workforce Dashboard')).toBeInTheDocument()
      expect(screen.getByText('42')).toBeInTheDocument()
      expect(screen.getByText('76.5%')).toBeInTheDocument()
      expect(screen.getByText('15 verified')).toBeInTheDocument()
    })
  })
})
