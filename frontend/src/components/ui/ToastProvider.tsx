import { useCallback, useState, type ReactNode } from 'react'
import { ToastContext, type ToastMessage } from '@/hooks/useToast'

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastMessage[]>([])

  const pushToast = useCallback(
    (title: string, variant: ToastMessage['variant'] = 'default') => {
      const id = Date.now() + Math.floor(Math.random() * 1000)
      setToasts((prev) => [...prev, { id, title, variant }])
      setTimeout(() => {
        setToasts((prev) => prev.filter((t) => t.id !== id))
      }, 4000)
    },
    [],
  )

  return (
    <ToastContext.Provider value={{ pushToast }}>
      {children}
      <div
        aria-live="polite"
        className="fixed bottom-4 right-4 z-50 flex max-w-sm flex-col gap-2"
      >
        {toasts.map((t) => (
          <div
            key={t.id}
            role="status"
            className={`rounded-md border px-4 py-2.5 text-sm shadow-lg ${
              t.variant === 'error'
                ? 'border-destructive bg-destructive text-destructive-foreground'
                : 'bg-card text-foreground'
            }`}
          >
            {t.title}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  )
}
