import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import appReducer, { setTheme, THEME_STORAGE_KEY } from '@/store/appSlice'
import { EmptyState, ErrorState, LoadingSkeleton } from '@/components/ui/StateFeedback'
import { ToastProvider } from '@/components/ui/ToastProvider'
import { useToast } from '@/hooks/useToast'

function ToastTrigger() {
  const { pushToast } = useToast()
  return (
    <button type="button" onClick={() => pushToast('Saved changes successfully', 'success')}>
      Notify
    </button>
  )
}

describe('Themes, Skeletons, States, and Toasts', () => {
  it('persists light and dark themes and renders feedback states', () => {
    const nextState = appReducer({ theme: 'light', sidebarCollapsed: false }, setTheme('dark'))
    expect(nextState.theme).toBe('dark')
    expect(localStorage.getItem(THEME_STORAGE_KEY)).toBe('dark')
    expect(document.documentElement.classList.contains('dark')).toBe(true)

    render(
      <ToastProvider>
        <LoadingSkeleton rows={2} />
        <EmptyState title="No Data" description="Nothing found yet." />
        <ErrorState message="Request timed out." />
        <ToastTrigger />
      </ToastProvider>,
    )

    expect(screen.getByLabelText('Loading content')).toBeInTheDocument()
    expect(screen.getByText('No Data')).toBeInTheDocument()
    expect(screen.getByRole('alert')).toHaveTextContent('Request timed out.')

    fireEvent.click(screen.getByRole('button', { name: 'Notify' }))
    expect(screen.getByRole('status')).toHaveTextContent('Saved changes successfully')
  })
})
