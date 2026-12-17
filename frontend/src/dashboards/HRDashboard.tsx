import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiClient } from '@/services/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

export interface WorkforceOverviewData {
  organization_name: string
  total_employees: number
  department_count: number
  average_utilization_pct: number
  active_projects: number
  training_completion_rate: number
  total_enrollments: number
  certification_summary: {
    total: number
    verified: number
    pending: number
    expired: number
  }
  department_comparison: Array<{
    department_id: string | null
    department_name: string
    headcount: number
    utilization_pct: number
    avg_proficiency: number
    active_projects: number
  }>
}

export function HRDashboard() {
  const [data, setData] = useState<WorkforceOverviewData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    apiClient
      .get<WorkforceOverviewData>('/analytics/overview/')
      .then((res) => {
        if (active) setData(res.data)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">HR Workforce Dashboard</h1>
        <p className="text-sm text-muted-foreground">
          Headcount distribution, utilization, training velocity, and certification compliance
        </p>
      </div>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading workforce metrics...</p>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-muted-foreground">Total Employees</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">{data?.total_employees ?? 0}</p>
                <p className="text-xs text-muted-foreground">
                  Across {data?.department_count ?? 0} department(s)
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-muted-foreground">Resource Utilization</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">{data?.average_utilization_pct ?? 0}%</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-muted-foreground">Training Completion</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">{data?.training_completion_rate ?? 0}%</p>
                <p className="text-xs text-muted-foreground">
                  {data?.total_enrollments ?? 0} total enrollments
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-muted-foreground">Certifications</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">
                  {data?.certification_summary.verified ?? 0} verified
                </p>
                <p className="text-xs text-muted-foreground">
                  {data?.certification_summary.pending ?? 0} pending ·{' '}
                  {data?.certification_summary.expired ?? 0} expired
                </p>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Department Headcount &amp; Utilization Comparison</CardTitle>
            </CardHeader>
            <CardContent className="h-72">
              {data && data.department_comparison.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.department_comparison}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="department_name" />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="headcount" fill="#3b82f6" name="Headcount" />
                    <Bar dataKey="utilization_pct" fill="#8b5cf6" name="Utilization %" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-sm text-muted-foreground">
                  Add departments and employees to view distribution charts.
                </p>
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}
