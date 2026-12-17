import { useEffect, useState, type FormEvent } from 'react'
import { apiClient } from '@/services/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'

interface BranchItem {
  id: string
  name: string
  code: string
  city: string
  country: string
  is_headquarters: boolean
}

interface OrgOverviewPayload {
  organization: {
    id: string
    name: string
    slug: string
    industry: string
    subscription_plan: string
    branches: BranchItem[]
    settings: {
      default_timezone: string
      work_hours_per_week: number
      skill_gap_threshold: number
      require_allocation_approval: boolean
      data_retention_days: number
      enable_ai_assistant: boolean
    }
  }
  metrics: {
    total_users: number
    active_users: number
    branches_count: number
  }
}

export function OrgAdminDashboard() {
  const [data, setData] = useState<OrgOverviewPayload | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [branchForm, setBranchForm] = useState({ name: '', code: '', city: '', country: 'Global' })
  const [feedback, setFeedback] = useState<string | null>(null)

  const loadOverview = async () => {
    try {
      const resp = await apiClient.get<OrgOverviewPayload>('/organizations/overview/')
      setData(resp.data)
      setError(null)
    } catch {
      setError('Unable to load organization administration metrics.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true
    apiClient
      .get<OrgOverviewPayload>('/organizations/overview/')
      .then((resp) => {
        if (!active) return
        setData(resp.data)
        setError(null)
      })
      .catch(() => {
        if (!active) return
        setError('Unable to load organization administration metrics.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const handleAddBranch = async (e: FormEvent) => {
    e.preventDefault()
    try {
      await apiClient.post('/organizations/branches/', branchForm)
      setBranchForm({ name: '', code: '', city: '', country: 'Global' })
      setFeedback('Branch created successfully.')
      await loadOverview()
    } catch {
      setError('Could not create branch. Ensure branch code is unique.')
    }
  }

  const handleToggleApproval = async () => {
    if (!data) return
    const next = !data.organization.settings.require_allocation_approval
    await apiClient.patch('/organizations/settings/', { require_allocation_approval: next })
    setFeedback('Organization governance settings updated.')
    await loadOverview()
  }

  if (loading) {
    return <div className="p-6 text-sm text-muted-foreground">Loading organization workspace...</div>
  }

  if (error || !data) {
    return (
      <div role="alert" className="rounded-md bg-destructive/10 p-4 text-sm text-destructive">
        {error || 'No organization data available.'}
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{data.organization.name}</h1>
          <p className="text-sm text-muted-foreground">
            Tenant slug: {data.organization.slug} · Industry: {data.organization.industry || 'General'}
          </p>
        </div>
        <Badge>{data.organization.subscription_plan}</Badge>
      </div>

      {feedback && <div className="rounded-md bg-secondary p-3 text-sm">{feedback}</div>}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">Total Users</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{data.metrics.total_users}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">Active Users</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{data.metrics.active_users}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">Office Branches</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{data.metrics.branches_count}</CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Branches</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <ul className="divide-y">
              {data.organization.branches.map((branch) => (
                <li key={branch.id} className="flex items-center justify-between py-2 text-sm">
                  <div>
                    <span className="font-medium">{branch.name}</span>{' '}
                    <span className="text-muted-foreground">({branch.code})</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-muted-foreground">{branch.city || branch.country}</span>
                    {branch.is_headquarters && <Badge variant="secondary">HQ</Badge>}
                  </div>
                </li>
              ))}
            </ul>
            <form onSubmit={handleAddBranch} className="grid grid-cols-1 gap-2 sm:grid-cols-3">
              <Input
                placeholder="Branch name"
                required
                value={branchForm.name}
                onChange={(e) => setBranchForm({ ...branchForm, name: e.target.value })}
              />
              <Input
                placeholder="Code (e.g. NYC)"
                required
                value={branchForm.code}
                onChange={(e) => setBranchForm({ ...branchForm, code: e.target.value.toUpperCase() })}
              />
              <Button type="submit">Add Branch</Button>
            </form>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Tenant Governance Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm">
            <div className="flex items-center justify-between">
              <span>Standard Weekly Capacity</span>
              <span className="font-semibold">{data.organization.settings.work_hours_per_week} hrs</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Data Retention Policy</span>
              <span className="font-semibold">{data.organization.settings.data_retention_days} days</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Manager Approval for AI Allocations</span>
              <Button type="button" variant="outline" size="sm" onClick={handleToggleApproval}>
                {data.organization.settings.require_allocation_approval ? 'Enabled' : 'Disabled'}
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
