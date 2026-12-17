import { render, screen, waitFor } from '@testing-library/react'
import { Provider } from 'react-redux'
import { configureStore } from '@reduxjs/toolkit'
import { describe, expect, it, vi } from 'vitest'
import authReducer from '@/store/authSlice'
import appReducer from '@/store/appSlice'
import { TrainingCoordinatorDashboard } from '@/dashboards/TrainingCoordinatorDashboard'

vi.mock('@/services/trainingService', () => ({
  trainingService: {
    getStats: vi.fn().mockResolvedValue({
      total_courses: 8,
      active_courses: 7,
      total_enrollments: 42,
      completed_enrollments: 30,
      completion_rate: 71.4,
      average_rating: 4.6,
      average_effectiveness: 4.5,
      upcoming_sessions: [
        {
          id: 's1',
          code: 'CRS-PY-01',
          title: 'Python Architecture',
          instructor_name: 'Dr. Ada',
          session_date: '2026-12-20T10:00:00Z',
          course_format: 'workshop',
        },
      ],
      course_breakdown: [
        {
          course_id: 's1',
          code: 'CRS-PY-01',
          title: 'Python Architecture',
          enrollments: 15,
          completed: 11,
        },
      ],
    }),
  },
}))

describe('TrainingCoordinatorDashboard', () => {
  it('renders KPI cards and upcoming training sessions', async () => {
    const store = configureStore({
      reducer: { auth: authReducer, app: appReducer },
    })

    render(
      <Provider store={store}>
        <TrainingCoordinatorDashboard />
      </Provider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Training Coordinator Dashboard')).toBeInTheDocument()
      expect(screen.getByText('71.4%')).toBeInTheDocument()
      expect(screen.getByText(/CRS-PY-01/)).toBeInTheDocument()
    })
  })
})
