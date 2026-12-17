import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import type { AppDispatch, RootState } from '@/store'
import { registerOrganization } from '@/store/authSlice'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function RegisterOrgPage() {
  const dispatch = useDispatch<AppDispatch>()
  const navigate = useNavigate()
  const { loading, error } = useSelector((state: RootState) => state.auth)
  const [form, setForm] = useState({
    organization_name: '',
    industry: '',
    country: 'Global',
    admin_first_name: '',
    admin_last_name: '',
    admin_email: '',
    admin_password: '',
  })

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    const result = await dispatch(registerOrganization(form))
    if (registerOrganization.fulfilled.match(result)) {
      navigate('/login')
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-background p-4">
      <Card className="w-full max-w-lg">
        <CardHeader>
          <CardTitle className="text-2xl">Register Organization</CardTitle>
          <p className="text-sm text-muted-foreground">
            Create an isolated multi-tenant workspace for your organization.
          </p>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-3">
            {error && (
              <div
                role="alert"
                className="rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive"
              >
                {error}
              </div>
            )}
            <div className="space-y-1">
              <label htmlFor="org-name" className="text-sm font-medium">
                Organization Name
              </label>
              <Input
                id="org-name"
                required
                value={form.organization_name}
                onChange={(e) => setForm({ ...form, organization_name: e.target.value })}
                placeholder="Acme Enterprise"
              />
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div className="space-y-1">
                <label htmlFor="admin-first" className="text-sm font-medium">
                  First Name
                </label>
                <Input
                  id="admin-first"
                  required
                  value={form.admin_first_name}
                  onChange={(e) => setForm({ ...form, admin_first_name: e.target.value })}
                />
              </div>
              <div className="space-y-1">
                <label htmlFor="admin-last" className="text-sm font-medium">
                  Last Name
                </label>
                <Input
                  id="admin-last"
                  required
                  value={form.admin_last_name}
                  onChange={(e) => setForm({ ...form, admin_last_name: e.target.value })}
                />
              </div>
            </div>
            <div className="space-y-1">
              <label htmlFor="admin-email" className="text-sm font-medium">
                Admin Email
              </label>
              <Input
                id="admin-email"
                type="email"
                required
                value={form.admin_email}
                onChange={(e) => setForm({ ...form, admin_email: e.target.value })}
              />
            </div>
            <div className="space-y-1">
              <label htmlFor="admin-password" className="text-sm font-medium">
                Password
              </label>
              <Input
                id="admin-password"
                type="password"
                minLength={8}
                required
                value={form.admin_password}
                onChange={(e) => setForm({ ...form, admin_password: e.target.value })}
              />
            </div>
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? 'Provisioning workspace...' : 'Create Organization Workspace'}
            </Button>
          </form>
          <p className="mt-4 text-center text-xs text-muted-foreground">
            Already registered?{' '}
            <Link to="/login" className="font-medium text-primary hover:underline">
              Sign in
            </Link>
          </p>
        </CardContent>
      </Card>
    </main>
  )
}
