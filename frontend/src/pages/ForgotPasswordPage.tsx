import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { apiClient } from '@/services/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [token, setToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [step, setStep] = useState<'request' | 'confirm'>('request')
  const [statusMessage, setStatusMessage] = useState<string | null>(null)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  const handleRequest = async (e: FormEvent) => {
    e.preventDefault()
    setErrorMessage(null)
    await apiClient.post('/auth/password-reset/request/', { email })
    setStatusMessage('If an active account exists, reset instructions have been dispatched.')
    setStep('confirm')
  }

  const handleConfirm = async (e: FormEvent) => {
    e.preventDefault()
    setErrorMessage(null)
    try {
      await apiClient.post('/auth/password-reset/confirm/', {
        token,
        new_password: newPassword,
      })
      setStatusMessage('Password updated. You may now sign in with your new password.')
    } catch {
      setErrorMessage('Invalid or expired reset token.')
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle>Password Recovery</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {statusMessage && (
            <div className="rounded-md bg-secondary p-3 text-sm">{statusMessage}</div>
          )}
          {errorMessage && (
            <div role="alert" className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
              {errorMessage}
            </div>
          )}

          {step === 'request' ? (
            <form onSubmit={handleRequest} className="space-y-3">
              <label htmlFor="reset-email" className="text-sm font-medium">
                Account Email
              </label>
              <Input
                id="reset-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
              <Button type="submit" className="w-full">
                Send Reset Instructions
              </Button>
            </form>
          ) : (
            <form onSubmit={handleConfirm} className="space-y-3">
              <Input
                placeholder="Paste reset token"
                required
                value={token}
                onChange={(e) => setToken(e.target.value)}
              />
              <Input
                type="password"
                placeholder="New password (min 8 chars)"
                minLength={8}
                required
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
              />
              <Button type="submit" className="w-full">
                Reset Password
              </Button>
            </form>
          )}
          <div className="text-center text-xs">
            <Link to="/login" className="text-primary hover:underline">
              Back to Sign In
            </Link>
          </div>
        </CardContent>
      </Card>
    </main>
  )
}
