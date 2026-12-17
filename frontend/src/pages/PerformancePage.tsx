import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiClient } from '@/services/api'
import type { RootState } from '@/store'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

interface GoalItem {
  id: string
  employee_name: string
  title: string
  target_value: number
  current_value: number
  progress_percentage: number
  status: string
}

interface ReviewItem {
  id: string
  employee_name: string
  review_period: string
  self_assessment_notes: string
  self_rating: number | null
  manager_feedback: string
  manager_rating: number | null
  overall_score: number
  status: string
}

interface FeedbackAnalytics {
  total_entries: number
  average_rating: number
  by_category: Array<{ category: string; count: number; avg_rating: number }>
}

export function PerformancePage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const isManager = ['super_admin', 'org_admin', 'hr_manager', 'project_manager'].includes(
    user?.role || '',
  )
  const [goals, setGoals] = useState<GoalItem[]>([])
  const [reviews, setReviews] = useState<ReviewItem[]>([])
  const [analytics, setAnalytics] = useState<FeedbackAnalytics | null>(null)
  const [goalTitle, setGoalTitle] = useState('')
  const [targetVal, setTargetVal] = useState('100')
  const [fbComment, setFbComment] = useState('')
  const [fbCategory, setFbCategory] = useState('peer')
  const [fbRating, setFbRating] = useState('5')
  const [loading, setLoading] = useState(true)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([
      apiClient.get<{ results: GoalItem[] }>('/performance/goals/'),
      apiClient.get<{ results: ReviewItem[] }>('/performance/reviews/'),
      apiClient.get<FeedbackAnalytics>('/performance/feedback/analytics/'),
    ])
      .then(([gRes, rRes, aRes]) => {
        if (active) {
          setGoals(gRes.data.results)
          setReviews(rRes.data.results)
          setAnalytics(aRes.data)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tick])

  const handleAddGoal = async (e: FormEvent) => {
    e.preventDefault()
    await apiClient.post('/performance/goals/', {
      title: goalTitle,
      target_value: Number(targetVal) || 100,
      current_value: 0,
    })
    setGoalTitle('')
    setTick((t) => t + 1)
  }

  const handleSubmitFeedback = async (e: FormEvent) => {
    e.preventDefault()
    await apiClient.post('/performance/feedback/', {
      category: fbCategory,
      rating: Number(fbRating) || 5,
      comments: fbComment,
    })
    setFbComment('')
    setTick((t) => t + 1)
  }

  const handleSelfAssess = async (reviewId: string) => {
    await apiClient.post(`/performance/reviews/${reviewId}/submit-self/`, {
      self_assessment_notes: 'Completed sprint milestones and technical objectives.',
      self_rating: 4,
    })
    setTick((t) => t + 1)
  }

  const handleManagerFinalize = async (reviewId: string) => {
    await apiClient.post(`/performance/reviews/${reviewId}/submit-manager/`, {
      manager_feedback: 'Strong cross-functional delivery and collaboration.',
      manager_rating: 5,
    })
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Performance &amp; Feedback</h1>
        <p className="text-sm text-muted-foreground">
          Track measurable goals, self-assessments, human manager reviews, and feedback sentiment
        </p>
      </div>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading performance workspace...</p>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Goals &amp; KPI Progress</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <form onSubmit={handleAddGoal} className="flex flex-wrap gap-2">
                  <Input
                    placeholder="New performance goal"
                    required
                    value={goalTitle}
                    onChange={(e) => setGoalTitle(e.target.value)}
                    className="flex-1"
                  />
                  <Input
                    type="number"
                    min={1}
                    value={targetVal}
                    onChange={(e) => setTargetVal(e.target.value)}
                    className="w-24"
                  />
                  <Button type="submit">Add Goal</Button>
                </form>
                <div className="space-y-2">
                  {goals.map((g) => (
                    <div
                      key={g.id}
                      className="flex items-center justify-between rounded-md border p-3 text-sm"
                    >
                      <div>
                        <p className="font-medium">{g.title}</p>
                        <p className="text-xs text-muted-foreground">
                          {g.employee_name} · {g.progress_percentage}%
                        </p>
                      </div>
                      <Badge variant="outline">{g.status}</Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>
                  Feedback Analytics ({analytics?.total_entries ?? 0} · Avg{' '}
                  {analytics?.average_rating ?? 0}/5)
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <form onSubmit={handleSubmitFeedback} className="grid grid-cols-1 gap-2 sm:grid-cols-4">
                  <select
                    aria-label="Feedback category"
                    value={fbCategory}
                    onChange={(e) => setFbCategory(e.target.value)}
                    className="h-10 rounded-md border border-input bg-background px-2 text-sm"
                  >
                    <option value="peer">Peer</option>
                    <option value="manager">Manager</option>
                    <option value="employee">Employee</option>
                    <option value="training">Training</option>
                  </select>
                  <Input
                    type="number"
                    min={1}
                    max={5}
                    value={fbRating}
                    onChange={(e) => setFbRating(e.target.value)}
                  />
                  <Input
                    placeholder="Feedback comment"
                    required
                    value={fbComment}
                    onChange={(e) => setFbComment(e.target.value)}
                    className="sm:col-span-2"
                  />
                  <Button type="submit" className="sm:col-span-4 sm:w-fit">
                    Submit Feedback
                  </Button>
                </form>

                {analytics && analytics.by_category.length > 0 && (
                  <div className="h-48">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={analytics.by_category}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="category" />
                        <YAxis allowDecimals={false} />
                        <Tooltip />
                        <Bar dataKey="count" fill="#6366f1" name="Entries" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Review Cycles</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {reviews.length === 0 ? (
                <p className="text-sm text-muted-foreground">No active review records yet.</p>
              ) : (
                reviews.map((rev) => (
                  <div
                    key={rev.id}
                    className="flex flex-col gap-2 rounded-md border p-3 text-sm sm:flex-row sm:items-center sm:justify-between"
                  >
                    <div>
                      <p className="font-medium">
                        {rev.employee_name} · {rev.review_period}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        Self: {rev.self_rating ?? '-'} / 5 · Manager: {rev.manager_rating ?? '-'}{' '}
                        / 5 · Score: {rev.overall_score}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge>{rev.status}</Badge>
                      {rev.status === 'draft' && (
                        <Button size="sm" variant="outline" onClick={() => handleSelfAssess(rev.id)}>
                          Submit Self-Assessment
                        </Button>
                      )}
                      {isManager && rev.status !== 'finalized' && (
                        <Button size="sm" onClick={() => handleManagerFinalize(rev.id)}>
                          Finalize Manager Review
                        </Button>
                      )}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}
