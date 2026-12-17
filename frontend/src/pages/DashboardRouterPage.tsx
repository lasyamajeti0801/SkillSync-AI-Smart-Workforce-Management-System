import { useSelector } from 'react-redux'
import type { RootState } from '@/store'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { OrgAdminDashboard } from '@/dashboards/OrgAdminDashboard'
import { SuperAdminDashboard } from '@/dashboards/SuperAdminDashboard'
import { EmployeeDashboard } from '@/dashboards/EmployeeDashboard'
import { HRDashboard } from '@/dashboards/HRDashboard'
import { ManagerDashboard } from '@/dashboards/ManagerDashboard'
import { TrainingCoordinatorDashboard } from '@/dashboards/TrainingCoordinatorDashboard'

export function DashboardRouterPage() {
  const { user } = useSelector((state: RootState) => state.auth)

  if (user?.role === 'super_admin') {
    return <SuperAdminDashboard />
  }

  if (user?.role === 'org_admin') {
    return <OrgAdminDashboard />
  }

  if (user?.role === 'hr_manager') {
    return <HRDashboard />
  }

  if (user?.role === 'employee') {
    return <EmployeeDashboard />
  }

  if (user?.role === 'project_manager') {
    return <ManagerDashboard />
  }

  if (user?.role === 'training_coordinator') {
    return <TrainingCoordinatorDashboard />
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Welcome, {user?.full_name}</h1>
          <p className="text-sm text-muted-foreground">
            Active workspace: {user?.organization_name || 'Platform Administration'}
          </p>
        </div>
        <Badge>{String(user?.role || 'member').replace('_', ' ')}</Badge>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Role Workspace Ready</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Your authenticated session is active with role-scoped navigation and tenant isolation.
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
