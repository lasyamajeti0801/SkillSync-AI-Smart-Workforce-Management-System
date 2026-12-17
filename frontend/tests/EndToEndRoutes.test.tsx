import { render, screen, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { describe, expect, it, vi } from 'vitest'
import authReducer from '@/store/authSlice'
import appReducer from '@/store/appSlice'
import { InternalJobsPage } from '@/pages/InternalJobsPage'
import { NotificationsPage } from '@/pages/NotificationsPage'

vi.mock('@/services/api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/services/api')>()
  return {
    ...actual,
    apiClient: {
      ...actual.apiClient,
      get: vi.fn((url: string) => {
        if (url === '/careers/jobs/') {
          return Promise.resolve({
            data: {
              results: [
                {
                  id: 'j1',
                  title: 'Staff Backend Engineer',
                  code: 'JOB-88',
                  department_name: 'Platform',
                  employment_type: 'Full-Time',
                  required_skills: ['Python', 'PostgreSQL'],
                  min_experience_years: '4.0',
                  is_open: true,
                },
              ],
            },
          })
        }
        if (url === '/careers/applications/') {
          return Promise.resolve({ data: { results: [] } })
        }
        if (url === '/notifications/') {
          return Promise.resolve({
            data: {
              results: [
                {
                  id: 'n1',
                  title: 'Certification Expiry Alert',
                  message: 'AWS SA expires in 14 days.',
                  category: 'certification_expiry',
                  is_read: false,
                  created_at: '2026-12-17T00:00:00Z',
                },
              ],
            },
          })
        }
        if (url === '/notifications/preferences/') {
          return Promise.resolve({
            data: {
              in_app_enabled: true,
              email_enabled: true,
              training_reminders: true,
              project_alerts: true,
              certification_expiry_alerts: true,
            },
          })
        }
        return Promise.resolve({ data: {} })
      }),
      post: vi.fn().mockResolvedValue({ data: {} }),
    },
  }
})

describe('End-to-End Frontend Feature Flows', () => {
  it('renders InternalJobsPage openings and NotificationsPage alerts with preferences', async () => {
    const store = configureStore({
      reducer: { auth: authReducer, app: appReducer },
    })

    const { rerender } = render(
      <Provider store={store}>
        <InternalJobsPage />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Staff Backend Engineer')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Apply Internally' })).toBeInTheDocument()
    })

    rerender(
      <Provider store={store}>
        <NotificationsPage />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Certification Expiry Alert')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: 'Email: On' })).toBeInTheDocument()
    })
  })
})
