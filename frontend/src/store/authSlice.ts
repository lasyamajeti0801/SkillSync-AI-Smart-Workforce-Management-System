import { createAsyncThunk, createSlice, type PayloadAction } from '@reduxjs/toolkit'
import { apiClient, TOKEN_STORAGE_KEYS } from '@/services/api'
import type {
  AuthUser,
  LoginCredentials,
  LoginResponse,
  OrganizationRegisterPayload,
} from '@/types/auth'

export interface AuthState {
  user: AuthUser | null
  accessToken: string | null
  refreshToken: string | null
  capabilities: string[]
  loading: boolean
  error: string | null
}

function loadStoredUser(): AuthUser | null {
  try {
    const raw = localStorage.getItem(TOKEN_STORAGE_KEYS.user)
    return raw ? (JSON.parse(raw) as AuthUser) : null
  } catch {
    return null
  }
}

const initialState: AuthState = {
  user: loadStoredUser(),
  accessToken: localStorage.getItem(TOKEN_STORAGE_KEYS.access),
  refreshToken: localStorage.getItem(TOKEN_STORAGE_KEYS.refresh),
  capabilities: [],
  loading: false,
  error: null,
}

export const loginUser = createAsyncThunk<LoginResponse, LoginCredentials, { rejectValue: string }>(
  'auth/login',
  async (credentials, { rejectWithValue }) => {
    try {
      const resp = await apiClient.post<LoginResponse>('/auth/login/', credentials)
      return resp.data
    } catch {
      return rejectWithValue('Invalid email or password.')
    }
  },
)

export const registerOrganization = createAsyncThunk<
  void,
  OrganizationRegisterPayload,
  { rejectValue: string }
>('auth/registerOrganization', async (payload, { rejectWithValue }) => {
  try {
    await apiClient.post('/organizations/register/', payload)
  } catch {
    return rejectWithValue('Organization registration failed. Verify inputs and email uniqueness.')
  }
})

export const fetchCurrentUser = createAsyncThunk<AuthUser, void, { rejectValue: string }>(
  'auth/fetchCurrentUser',
  async (_, { rejectWithValue }) => {
    try {
      const resp = await apiClient.get<AuthUser>('/auth/me/')
      return resp.data
    } catch {
      return rejectWithValue('Session expired.')
    }
  },
)

export const logoutUser = createAsyncThunk('auth/logout', async (_, { getState }) => {
  const state = getState() as { auth: AuthState }
  if (state.auth.refreshToken) {
    try {
      await apiClient.post('/auth/logout/', { refresh: state.auth.refreshToken })
    } catch {
      // Clear local session regardless of server response
    }
  }
})

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    clearAuthError(state) {
      state.error = null
    },
    setCredentials(state, action: PayloadAction<LoginResponse>) {
      state.user = action.payload.user
      state.accessToken = action.payload.access
      state.refreshToken = action.payload.refresh
      localStorage.setItem(TOKEN_STORAGE_KEYS.access, action.payload.access)
      localStorage.setItem(TOKEN_STORAGE_KEYS.refresh, action.payload.refresh)
      localStorage.setItem(TOKEN_STORAGE_KEYS.user, JSON.stringify(action.payload.user))
    },
    forceLogout(state) {
      state.user = null
      state.accessToken = null
      state.refreshToken = null
      state.capabilities = []
      localStorage.removeItem(TOKEN_STORAGE_KEYS.access)
      localStorage.removeItem(TOKEN_STORAGE_KEYS.refresh)
      localStorage.removeItem(TOKEN_STORAGE_KEYS.user)
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loginUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.loading = false
        state.user = action.payload.user
        state.accessToken = action.payload.access
        state.refreshToken = action.payload.refresh
        localStorage.setItem(TOKEN_STORAGE_KEYS.access, action.payload.access)
        localStorage.setItem(TOKEN_STORAGE_KEYS.refresh, action.payload.refresh)
        localStorage.setItem(TOKEN_STORAGE_KEYS.user, JSON.stringify(action.payload.user))
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload || 'Sign in failed.'
      })
      .addCase(registerOrganization.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(registerOrganization.fulfilled, (state) => {
        state.loading = false
      })
      .addCase(registerOrganization.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload || 'Registration failed.'
      })
      .addCase(fetchCurrentUser.fulfilled, (state, action) => {
        state.user = action.payload
        localStorage.setItem(TOKEN_STORAGE_KEYS.user, JSON.stringify(action.payload))
      })
      .addCase(logoutUser.fulfilled, (state) => {
        state.user = null
        state.accessToken = null
        state.refreshToken = null
        state.capabilities = []
        localStorage.removeItem(TOKEN_STORAGE_KEYS.access)
        localStorage.removeItem(TOKEN_STORAGE_KEYS.refresh)
        localStorage.removeItem(TOKEN_STORAGE_KEYS.user)
      })
  },
})

export const { clearAuthError, setCredentials, forceLogout } = authSlice.actions
export default authSlice.reducer
