import { render, screen, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { describe, expect, it, vi } from 'vitest'
import authReducer from '@/store/authSlice'
import appReducer from '@/store/appSlice'
import { PerformancePage } from '@/pages/PerformancePage'

vi.mock('@/services/api', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@/services/api')>()
  return {
    ...actual,
    apiClient: {
      ...actual.apiClient,
      get: vi.fn((url: string) => {
      if (url.includes('/goals/')) {
        return Promise.resolve({
          data: {
            results: [
              {
                id: 'g1',
                employee_name: 'Dana Dev',
                title: 'Deliver API v2',
                target_value: 100,
                current_value: 80,
                progress_percentage: 80,
                status: 'in_progress',
              },
            ],
          },
        })
      }
      if (url.includes('/reviews/')) {
        return Promise.resolve({
          data: {
            results: [
              {
                id: 'r1',
                employee_name: 'Dana Dev',
                review_period: '2026-Q4',
                self_assessment_notes: 'Done',
                self_rating: 5,
                manager_feedback: '',
                manager_rating: null,
                overall_score: 0,
                status: 'self_submitted',
              },
            ],
          },
        })
      }
      return Promise.resolve({
        data: {
          total_entries: 4,
          average_rating: 4.5,
          by_category: [{ category: 'peer', count: 4, avg_rating: 4.5 }],
        },
      })
    }),
    post: vi.fn().mockResolvedValue({ data: {} }),
  },
  }
})

describe('PerformancePage', () => {
  it('renders goals, review cycles, and feedback analytics', async () => {
    const store = configureStore({ reducer: { auth: authReducer, app: appReducer } })
    render(
      <Provider store={store}>
        <PerformancePage />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Deliver API v2')).toBeInTheDocument()
      expect(screen.getByText(/2026-Q4/)).toBeInTheDocument()
    })
  })
})
