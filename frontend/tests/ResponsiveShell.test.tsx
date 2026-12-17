import { fireEvent, render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { MemoryRouter } from 'react-router-dom'
import { configureStore } from '@reduxjs/toolkit'
import { describe, expect, it } from 'vitest'
import authReducer from '@/store/authSlice'
import appReducer from '@/store/appSlice'
import { AppShell } from '@/components/layout/AppShell'

describe('Responsive AppShell', () => {
  it('toggles mobile drawer menu and renders workspace header', () => {
    const store = configureStore({
      reducer: { auth: authReducer, app: appReducer },
      preloadedState: {
        auth: {
          user: {
            id: 'u1',
            email: 'hr@demo.org',
            first_name: 'Hannah',
            last_name: 'HR',
            full_name: 'Hannah HR',
            role: 'hr_manager' as const,
            organization_id: 'org1',
            organization_name: 'Demo Enterprise Corp',
            is_verified: true,
          },
          accessToken: 'tok',
          refreshToken: 'ref',
          capabilities: [],
          loading: false,
          error: null,
        },
        app: { theme: 'light' as const, sidebarCollapsed: false },
      },
    })

    render(
      <Provider store={store}>
        <MemoryRouter>
          <AppShell>
            <div>Main Workspace</div>
          </AppShell>
        </MemoryRouter>
      </Provider>,
    )

    expect(screen.getByText('Demo Enterprise Corp')).toBeInTheDocument()
    const openBtn = screen.getByRole('button', { name: 'Open navigation menu' })
    fireEvent.click(openBtn)
    const closeBtn = screen.getByRole('button', { name: 'Close navigation menu' })
    expect(closeBtn).toBeInTheDocument()
    fireEvent.click(closeBtn)
  })
})
