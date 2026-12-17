import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiClient } from '@/services/api'
import type { WorkforceOverviewData } from '@/dashboards/HRDashboard'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface ForecastRow {
  department_name: string
  horizon_months: number
  predicted_headcount: number
  current_headcount: number
  projected_shortage: number
  confidence_lower: number
  confidence_upper: number
}

export function AnalyticsPage() {
  const [overview, setOverview] = useState<WorkforceOverviewData | null>(null)
  const [forecasts, setForecasts] = useState<ForecastRow[]>([])
  const [forecastNote, setForecastNote] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    Promise.all([
      apiClient.get<WorkforceOverviewData>('/analytics/overview/'),
      apiClient.get<{ forecasts: ForecastRow[]; limitations: string }>('/analytics/forecasts/'),
    ])
      .then(([ovRes, fcRes]) => {
        if (active) {
          setOverview(ovRes.data)
          setForecasts(fcRes.data.forecasts)
          setForecastNote(fcRes.data.limitations)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const triggerDownload = async (endpoint: string, filename: string) => {
    const resp = await apiClient.get(endpoint, { responseType: 'blob' })
    const url = URL.createObjectURL(resp.data as Blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Reports &amp; Workforce Analytics</h1>
          <p className="text-sm text-muted-foreground">
            Department comparisons, utilization intelligence, XGBoost demand forecasts, and exports
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            type="button"
            variant="outline"
            onClick={() => triggerDownload('/analytics/reports/pdf/', 'skillsync_report.pdf')}
          >
            Export PDF
          </Button>
          <Button
            type="button"
            onClick={() => triggerDownload('/analytics/reports/excel/', 'skillsync_report.xlsx')}
          >
            Export Excel
          </Button>
        </div>
      </div>

      {loading ? (
        <p className="text-sm text-muted-foreground">Computing workforce analytics...</p>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Department Comparison</CardTitle>
              </CardHeader>
              <CardContent className="h-72">
                {overview && overview.department_comparison.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={overview.department_comparison}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="department_name" />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="headcount" fill="#2563eb" name="Headcount" />
                      <Bar dataKey="active_projects" fill="#10b981" name="Active Projects" />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="text-sm text-muted-foreground">No department metrics recorded yet.</p>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>XGBoost Workforce Demand Forecast (+3 Months)</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {forecasts.map((f) => (
                  <div
                    key={f.department_name}
                    className="flex items-center justify-between rounded-md border p-3 text-sm"
                  >
                    <div>
                      <p className="font-medium">{f.department_name}</p>
                      <p className="text-xs text-muted-foreground">
                        Current: {f.current_headcount} · Predicted: {f.predicted_headcount} (90% CI:{' '}
                        {f.confidence_lower}–{f.confidence_upper})
                      </p>
                    </div>
                    <Badge variant={f.projected_shortage > 0 ? 'destructive' : 'outline'}>
                      {f.projected_shortage > 0
                        ? `Shortage: ${f.projected_shortage}`
                        : 'Balanced'}
                    </Badge>
                  </div>
                ))}
                {forecastNote && (
                  <p className="text-xs text-muted-foreground">Note: {forecastNote}</p>
                )}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  )
}
