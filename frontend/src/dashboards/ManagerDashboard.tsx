import { useEffect, useState } from 'react'
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { projectService } from '@/services/projectService'
import type { ProjectRecord } from '@/types/project'
import { ProjectsPage } from '@/pages/ProjectsPage'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

export function ManagerDashboard() {
  const [projects, setProjects] = useState<ProjectRecord[]>([])

  useEffect(() => {
    let active = true
    projectService.list().then((res) => {
      if (active) setProjects(res.results)
    })
    return () => {
      active = false
    }
  }, [])

  const activeProjects = projects.filter((p) => p.status === 'active').length
  const chartData = projects.map((p) => ({
    code: p.code,
    progress: p.progress_percentage,
  }))

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Total Projects</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{projects.length}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Active Projects</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">{activeProjects}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Portfolio Avg Progress</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">
            {projects.length
              ? Math.round(
                  projects.reduce((acc, p) => acc + p.progress_percentage, 0) / projects.length,
                )
              : 0}
            %
          </CardContent>
        </Card>
      </div>

      {chartData.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Project Delivery Progress (%)</CardTitle>
          </CardHeader>
          <CardContent className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <XAxis dataKey="code" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Bar dataKey="progress" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      )}

      <ProjectsPage />
    </div>
  )
}
