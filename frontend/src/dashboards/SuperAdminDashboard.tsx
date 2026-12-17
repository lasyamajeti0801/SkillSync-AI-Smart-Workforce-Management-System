import { useEffect, useState } from 'react'
import { apiClient } from '@/services/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

interface PlatformOrgRow {
  id: string
  name: string
  slug: string
  subscription_plan: string
  is_active: boolean
  users_count: number
  branches_count: number
}

interface PlatformOverview {
  total_organizations: number
  active_organizations: number
  total_users: number
  active_users: number
  organizations: PlatformOrgRow[]
}

interface SystemHealthData {
  status: string
  database: { connected: boolean; latency_ms: number; vendor: string }
  runtime: { python: string; django: string }
  security_events_24h: number
  total_audit_logs: number
}

export function SuperAdminDashboard() {
  const [overview, setOverview] = useState<PlatformOverview | null>(null)
  const [health, setHealth] = useState<SystemHealthData | null>(null)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const [ovResp, healthResp] = await Promise.all([
        apiClient.get<PlatformOverview>('/organizations/platform-overview/'),
        apiClient.get<SystemHealthData>('/organizations/system-health/'),
      ])
      setOverview(ovResp.data)
      setHealth(healthResp.data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true
    Promise.all([
      apiClient.get<PlatformOverview>('/organizations/platform-overview/'),
      apiClient.get<SystemHealthData>('/organizations/system-health/'),
    ])
      .then(([ovResp, healthResp]) => {
        if (active) {
          setOverview(ovResp.data)
          setHealth(healthResp.data)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const toggleActive = async (org: PlatformOrgRow) => {
    await apiClient.patch(`/organizations/${org.id}/subscription/`, { is_active: !org.is_active })
    await load()
  }

  if (loading) {
    return <div className="p-6 text-sm text-muted-foreground">Loading platform telemetry...</div>
  }

  if (!overview) {
    return <div className="p-6 text-sm text-muted-foreground">No platform metrics available.</div>
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Platform Super Administration</h1>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Total Organizations</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{overview.total_organizations}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Active Tenants</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{overview.active_organizations}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Total Users</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{overview.total_users}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Active Users</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{overview.active_users}</CardContent>
        </Card>
      </div>

      {health && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-muted-foreground">System Health</CardTitle>
            </CardHeader>
            <CardContent className="text-sm">
              <Badge>{health.status}</Badge> · DB {health.database.vendor} ({health.database.latency_ms}ms)
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-muted-foreground">Runtime Stack</CardTitle>
            </CardHeader>
            <CardContent className="text-sm font-medium">
              Python {health.runtime.python} · Django {health.runtime.django}
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle className="text-sm text-muted-foreground">Security Events (24h)</CardTitle>
            </CardHeader>
            <CardContent className="text-sm">
              <span className="text-xl font-bold">{health.security_events_24h}</span> denied / flagged ({health.total_audit_logs} total logs)
            </CardContent>
          </Card>
        </div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Registered Organizations</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b text-muted-foreground">
                  <th className="py-2">Organization</th>
                  <th className="py-2">Plan</th>
                  <th className="py-2">Users</th>
                  <th className="py-2">Branches</th>
                  <th className="py-2">Status</th>
                  <th className="py-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {overview.organizations.map((org) => (
                  <tr key={org.id}>
                    <td className="py-2 font-medium">{org.name}</td>
                    <td className="py-2">
                      <Badge variant="outline">{org.subscription_plan}</Badge>
                    </td>
                    <td className="py-2">{org.users_count}</td>
                    <td className="py-2">{org.branches_count}</td>
                    <td className="py-2">
                      <Badge variant={org.is_active ? 'default' : 'destructive'}>
                        {org.is_active ? 'Active' : 'Suspended'}
                      </Badge>
                    </td>
                    <td className="py-2 text-right">
                      <Button variant="outline" size="sm" onClick={() => toggleActive(org)}>
                        {org.is_active ? 'Suspend' : 'Activate'}
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
