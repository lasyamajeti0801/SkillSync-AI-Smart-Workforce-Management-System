import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { configureStore } from '@reduxjs/toolkit'
import appReducer from '@/store/appSlice'
import authReducer, { setCredentials } from '@/store/authSlice'
import { LoginPage } from '@/pages/LoginPage'
import { RegisterOrgPage } from '@/pages/RegisterOrgPage'
import { ProtectedRoute } from '@/components/layout/ProtectedRoute'
import { AppShell } from '@/components/layout/AppShell'
import { DashboardRouterPage } from '@/pages/DashboardRouterPage'

function createTestStore() {
  return configureStore({
    reducer: { app: appReducer, auth: authReducer },
  })
}

describe('Authentication frontend views', () => {
  it('renders login and registration forms', () => {
    const testStore = createTestStore()
    render(
      <Provider store={testStore}>
        <MemoryRouter initialEntries={['/login']}>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterOrgPage />} />
          </Routes>
        </MemoryRouter>
      </Provider>,
    )
    expect(screen.getByLabelText('Work Email')).toBeInTheDocument()
    expect(screen.getByLabelText('Password')).toBeInTheDocument()
    expect(screen.getByText('Register organization')).toBeInTheDocument()
  })

  it('renders role-scoped AppShell for authenticated org_admin', () => {
    const testStore = createTestStore()
    testStore.dispatch(
      setCredentials({
        access: 'jwt-access',
        refresh: 'jwt-refresh',
        user: {
          id: 'u1',
          email: 'admin@acme.io',
          first_name: 'Maya',
          last_name: 'Lin',
          full_name: 'Maya Lin',
          role: 'org_admin',
          organization_id: 'org-1',
          organization_name: 'Acme Robotics',
          is_verified: true,
        },
      }),
    )
    render(
      <Provider store={testStore}>
        <MemoryRouter initialEntries={['/dashboard']}>
          <Routes>
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <AppShell>
                    <DashboardRouterPage />
                  </AppShell>
                </ProtectedRoute>
              }
            />
          </Routes>
        </MemoryRouter>
      </Provider>,
    )
    expect(screen.getByText('Maya Lin')).toBeInTheDocument()
    expect(screen.getByText('Acme Robotics')).toBeInTheDocument()
    expect(screen.getByText('Organization')).toBeInTheDocument()
    expect(screen.queryByText('Platform Security')).not.toBeInTheDocument()
  })
})
