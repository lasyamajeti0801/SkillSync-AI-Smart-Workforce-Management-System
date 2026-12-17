import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { trainingService } from '@/services/trainingService'
import type { TrainingStats } from '@/types/training'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

export function TrainingCoordinatorDashboard() {
  const [stats, setStats] = useState<TrainingStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    trainingService
      .getStats()
      .then((res) => {
        if (active) setStats(res)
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
        <h1 className="text-2xl font-bold tracking-tight">Training Coordinator Dashboard</h1>
        <p className="text-sm text-muted-foreground">
          Monitor course enrollments, completion velocity, effectiveness ratings, and upcoming
          sessions
        </p>
      </div>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading training analytics...</p>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Training Programs
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">{stats?.total_courses ?? 0}</p>
                <p className="text-xs text-muted-foreground">
                  {stats?.active_courses ?? 0} active courses
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Course Enrollments
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">{stats?.total_enrollments ?? 0}</p>
                <p className="text-xs text-muted-foreground">
                  {stats?.completed_enrollments ?? 0} completed
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Completion Rate
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">{stats?.completion_rate ?? 0}%</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Training Effectiveness
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-2xl font-bold">
                  {stats?.average_effectiveness ?? 0} / 5.0
                </p>
                <p className="text-xs text-muted-foreground">
                  Avg rating: {stats?.average_rating ?? 0}/5
                </p>
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Course Enrollments vs Completions</CardTitle>
              </CardHeader>
              <CardContent className="h-72">
                {stats && stats.course_breakdown.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.course_breakdown}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="code" />
                      <YAxis allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="enrollments" fill="#3b82f6" name="Enrolled" />
                      <Bar dataKey="completed" fill="#10b981" name="Completed" />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="text-sm text-muted-foreground">
                    No course enrollment data available yet.
                  </p>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Upcoming Training Sessions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                {stats && stats.upcoming_sessions.length > 0 ? (
                  stats.upcoming_sessions.map((s) => (
                    <div
                      key={s.id}
                      className="flex items-center justify-between rounded-md border p-3 text-sm"
                    >
                      <div>
                        <p className="font-medium">
                          {s.code} · {s.title}
                        </p>
                        <p className="text-xs text-muted-foreground">
                          Instructor: {s.instructor_name || 'Internal SME'} ·{' '}
                          {new Date(s.session_date).toLocaleDateString()}
                        </p>
                      </div>
                      <Badge variant="outline">{s.course_format.replace('_', ' ')}</Badge>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-muted-foreground">
                    No upcoming instructor-led sessions scheduled.
                  </p>
                )}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  )
}
