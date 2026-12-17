import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Provider } from 'react-redux'
import { store } from '@/store'
import App from '@/App'

describe('App bootstrap', () => {
  it('renders SkillSync AI shell', () => {
    render(
      <Provider store={store}>
        <App />
      </Provider>,
    )
    expect(screen.getByText('SkillSync AI')).toBeInTheDocument()
    expect(screen.getByText('Smart Workforce Management System')).toBeInTheDocument()
  })
})
