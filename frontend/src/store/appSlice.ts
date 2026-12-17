import { createSlice, type PayloadAction } from '@reduxjs/toolkit'

export const THEME_STORAGE_KEY = 'skillsync_theme'

export interface AppUiState {
  theme: 'light' | 'dark'
  sidebarCollapsed: boolean
}

function getInitialTheme(): 'light' | 'dark' {
  try {
    const stored = localStorage.getItem(THEME_STORAGE_KEY)
    if (stored === 'dark' || stored === 'light') {
      if (typeof document !== 'undefined') {
        document.documentElement.classList.toggle('dark', stored === 'dark')
      }
      return stored
    }
  } catch {
    // Ignore storage unavailability in restricted contexts
  }
  return 'light'
}

const initialState: AppUiState = {
  theme: getInitialTheme(),
  sidebarCollapsed: false,
}

const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    setTheme(state, action: PayloadAction<'light' | 'dark'>) {
      state.theme = action.payload
      try {
        localStorage.setItem(THEME_STORAGE_KEY, action.payload)
      } catch {
        // Ignore storage write errors
      }
      if (typeof document !== 'undefined') {
        document.documentElement.classList.toggle('dark', action.payload === 'dark')
      }
    },
    toggleSidebar(state) {
      state.sidebarCollapsed = !state.sidebarCollapsed
    },
  },
})

export const { setTheme, toggleSidebar } = appSlice.actions
export default appSlice.reducer
