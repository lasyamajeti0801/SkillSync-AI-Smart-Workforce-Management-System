import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { store } from '@/store'
import App from '@/App'

describe('App authentication routing', () => {
  it('redirects unauthenticated users to login page', () => {
    localStorage.clear()
    render(
      <Provider store={store}>
        <App />
      </Provider>,
    )
    expect(screen.getByText('Sign in to SkillSync AI')).toBeInTheDocument()
  })
})
