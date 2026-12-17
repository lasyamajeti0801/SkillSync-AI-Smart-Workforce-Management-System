import { describe, expect, it, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import appReducer from '@/store/appSlice'
import authReducer from '@/store/authSlice'
import { apiClient } from '@/services/api'
import { OrgAdminDashboard } from '@/dashboards/OrgAdminDashboard'

describe('OrgAdminDashboard', () => {
  it('fetches and renders live organization metrics and branches', async () => {
    vi.spyOn(apiClient, 'get').mockResolvedValueOnce({
      data: {
        organization: {
          id: 'org-1',
          name: 'Horizon Robotics',
          slug: 'horizon-robotics',
          industry: 'Robotics',
          subscription_plan: 'enterprise',
          branches: [
            { id: 'b1', name: 'Austin HQ', code: 'HQ', city: 'Austin', country: 'USA', is_headquarters: true },
          ],
          settings: {
            default_timezone: 'UTC',
            work_hours_per_week: 40,
            skill_gap_threshold: 0.35,
            require_allocation_approval: true,
            data_retention_days: 365,
            enable_ai_assistant: true,
          },
        },
        metrics: { total_users: 12, active_users: 11, branches_count: 1 },
      },
    })

    const store = configureStore({ reducer: { app: appReducer, auth: authReducer } })
    render(
      <Provider store={store}>
        <OrgAdminDashboard />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Horizon Robotics')).toBeInTheDocument()
      expect(screen.getByText('Austin HQ')).toBeInTheDocument()
      expect(screen.getByText('12')).toBeInTheDocument()
    })
  })
})
