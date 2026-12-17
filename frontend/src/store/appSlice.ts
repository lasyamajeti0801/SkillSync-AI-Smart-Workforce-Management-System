import { createSlice, type PayloadAction } from '@reduxjs/toolkit'

export interface AppUiState {
  theme: 'light' | 'dark'
  sidebarCollapsed: boolean
}

const initialState: AppUiState = {
  theme: 'light',
  sidebarCollapsed: false,
}

const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    setTheme(state, action: PayloadAction<'light' | 'dark'>) {
      state.theme = action.payload
    },
    toggleSidebar(state) {
      state.sidebarCollapsed = !state.sidebarCollapsed
    },
  },
})

export const { setTheme, toggleSidebar } = appSlice.actions
export default appSlice.reducer
