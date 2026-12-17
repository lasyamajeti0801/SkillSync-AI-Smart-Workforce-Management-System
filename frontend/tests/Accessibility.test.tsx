import { fireEvent, render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { MemoryRouter } from 'react-router-dom'
import { configureStore } from '@reduxjs/toolkit'
import { describe, expect, it } from 'vitest'
import authReducer from '@/store/authSlice'
import appReducer from '@/store/appSlice'
import { AppShell } from '@/components/layout/AppShell'

describe('Accessibility and Keyboard Navigation', () => {
  it('provides skip link, aria-current page state, and Escape key drawer close', () => {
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
            organization_name: 'Demo Corp',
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
        <MemoryRouter initialEntries={['/dashboard']}>
          <AppShell>
            <h1>Accessible Main</h1>
          </AppShell>
        </MemoryRouter>
      </Provider>,
    )

    const skip = screen.getByRole('link', { name: 'Skip to main content' })
    expect(skip).toHaveAttribute('href', '#main-content')
    expect(screen.getByRole('main')).toHaveAttribute('id', 'main-content')

    const activeNav = screen.getByRole('link', { name: 'Overview' })
    expect(activeNav).toHaveAttribute('aria-current', 'page')

    const openBtn = screen.getByRole('button', { name: 'Open navigation menu' })
    fireEvent.click(openBtn)
    expect(openBtn).toHaveAttribute('aria-expanded', 'true')
    fireEvent.keyDown(window, { key: 'Escape' })
    expect(openBtn).toHaveAttribute('aria-expanded', 'false')
  })
})
