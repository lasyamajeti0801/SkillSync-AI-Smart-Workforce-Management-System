import { createContext, useContext } from 'react'

export interface ToastMessage {
  id: number
  title: string
  variant?: 'default' | 'success' | 'error'
}

export interface ToastContextValue {
  pushToast: (title: string, variant?: ToastMessage['variant']) => void
}

export const ToastContext = createContext<ToastContextValue>({
  pushToast: () => {},
})

export function useToast() {
  return useContext(ToastContext)
}
