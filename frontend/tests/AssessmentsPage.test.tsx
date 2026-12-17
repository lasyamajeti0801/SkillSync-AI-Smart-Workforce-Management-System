import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { assessmentService } from '@/services/assessmentService'
import { AssessmentsPage } from '@/pages/AssessmentsPage'

describe('AssessmentsPage', () => {
  it('launches timed assessment, selects answer, and submits score', async () => {
    vi.spyOn(assessmentService, 'list').mockResolvedValueOnce({
      count: 1,
      next: null,
      previous: null,
      results: [
        {
          id: 'a1',
          title: 'TypeScript Mastery',
          skill: 's1',
          skill_name: 'TypeScript',
          description: 'Core TS types',
          duration_minutes: 10,
          passing_score_percentage: 70,
          is_active: true,
          question_count: 1,
        },
      ],
    })
    vi.spyOn(assessmentService, 'startAttempt').mockResolvedValueOnce({
      attempt: {
        id: 'att1',
        assessment: 'a1',
        assessment_title: 'TypeScript Mastery',
        skill_name: 'TypeScript',
        employee: 'e1',
        started_at: '2026-12-17T00:00:00Z',
        expires_at: '2026-12-17T00:10:00Z',
        submitted_at: null,
        status: 'in_progress',
        score_percentage: 0,
        passed: false,
      },
      questions: [
        {
          id: 'q1',
          prompt: 'Which keyword creates a type alias?',
          options: ['type', 'struct'],
          points: 1,
          difficulty: 'beginner',
          order: 1,
        },
      ],
    })
    vi.spyOn(assessmentService, 'submitAttempt').mockResolvedValueOnce({
      id: 'att1',
      assessment: 'a1',
      assessment_title: 'TypeScript Mastery',
      skill_name: 'TypeScript',
      employee: 'e1',
      started_at: '2026-12-17T00:00:00Z',
      expires_at: '2026-12-17T00:10:00Z',
      submitted_at: '2026-12-17T00:02:00Z',
      status: 'submitted',
      score_percentage: 100,
      passed: true,
    })

    render(<AssessmentsPage />)

    await waitFor(() => {
      expect(screen.getByText('TypeScript Mastery')).toBeInTheDocument()
    })

    fireEvent.click(screen.getByRole('button', { name: 'Start Assessment' }))

    await waitFor(() => {
      expect(screen.getByTestId('assessment-timer')).toHaveTextContent('10:00')
      expect(screen.getByText('1. Which keyword creates a type alias?')).toBeInTheDocument()
    })

    fireEvent.click(screen.getByLabelText('type'))
    fireEvent.click(screen.getByRole('button', { name: 'Submit Assessment' }))

    await waitFor(() => {
      expect(screen.getByText('100%')).toBeInTheDocument()
      expect(screen.getByText('Passed · Skill Verified')).toBeInTheDocument()
    })
  })
})
