import { useEffect, useState, type FormEvent } from 'react'
import { projectService } from '@/services/projectService'
import type { ProjectPriority, ProjectRecord } from '@/types/project'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function ProjectsPage() {
  const [projects, setProjects] = useState<ProjectRecord[]>([])
  const [name, setName] = useState('')
  const [code, setCode] = useState('')
  const [priority, setPriority] = useState<ProjectPriority>('medium')
  const [deadline, setDeadline] = useState('')
  const [loading, setLoading] = useState(true)
  const [tick, setTick] = useState(0)
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null)
  const [recLoading, setRecLoading] = useState(false)
  const [recommendations, setRecommendations] = useState<
    Array<{
      employee_id: string
      employee_name: string
      employee_code: string
      job_title: string
      availability_percentage: number
      match_score: number
      semantic_score: number
      matched_skills: string[]
      missing_skills: string[]
      rationale: string
    }>
  >([])

  useEffect(() => {
    let active = true
    projectService
      .list()
      .then((res) => {
        if (active) setProjects(res.results)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tick])

  const [feedback, setFeedback] = useState<string | null>(null)

  const handleLoadRecommendations = async (projectId: string) => {
    setSelectedProjectId(projectId)
    setRecLoading(true)
    setFeedback(null)
    try {
      const data = await projectService.getRecommendations(projectId)
      setRecommendations(data.recommendations)
    } finally {
      setRecLoading(false)
    }
  }

  const handlePropose = async (employeeId: string) => {
    if (!selectedProjectId) return
    setFeedback(null)
    await projectService.proposeAllocation(selectedProjectId, {
      employee: employeeId,
      allocation_percentage: 50,
    })
    setFeedback('Allocation proposed — approve or reject in the project card below.')
    setTick((t) => t + 1)
  }

  const handleDecision = async (assignmentId: string, decision: 'approve' | 'reject') => {
    setFeedback(null)
    try {
      await projectService.decideAllocation(assignmentId, decision)
      setFeedback(`Allocation ${decision === 'approve' ? 'approved' : 'rejected'}.`)
      setTick((t) => t + 1)
    } catch {
      setFeedback('Could not update allocation (check capacity limits).')
    }
  }

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault()
    await projectService.create({
      name,
      code,
      priority,
      status: 'active',
      deadline: deadline || null,
    })
    setName('')
    setCode('')
    setDeadline('')
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Projects &amp; Resource Planning</h1>
        <p className="text-sm text-muted-foreground">
          Track delivery progress, deadlines, required skills, and team allocations
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Launch New Project</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCreate} className="grid grid-cols-1 gap-3 sm:grid-cols-5">
            <Input
              placeholder="Project name"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              placeholder="Code (e.g. PRJ-01)"
              required
              value={code}
              onChange={(e) => setCode(e.target.value.toUpperCase())}
            />
            <select
              aria-label="Project priority"
              value={priority}
              onChange={(e) => setPriority(e.target.value as ProjectPriority)}
              className="h-10 rounded-md border border-input bg-background px-3 text-sm"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
            <Input
              type="date"
              aria-label="Deadline"
              value={deadline}
              onChange={(e) => setDeadline(e.target.value)}
            />
            <Button type="submit">Create Project</Button>
          </form>
        </CardContent>
      </Card>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading projects...</p>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {projects.map((p) => (
            <Card key={p.id}>
              <CardHeader className="flex flex-row items-center justify-between gap-2">
                <div>
                  <CardTitle>{p.name}</CardTitle>
                  <p className="text-xs text-muted-foreground">
                    {p.code} · Deadline: {p.deadline || 'TBD'}
                  </p>
                </div>
                <div className="flex items-center gap-1.5">
                  <Badge variant="outline">{p.priority}</Badge>
                  <Badge>{p.status}</Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <div className="space-y-1">
                  <div className="flex justify-between text-xs">
                    <span>Progress</span>
                    <span className="font-semibold">{p.progress_percentage}%</span>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-secondary">
                    <div
                      className="h-full bg-primary transition-all"
                      style={{ width: `${p.progress_percentage}%` }}
                    />
                  </div>
                </div>
                <div className="text-xs text-muted-foreground">
                  Requirements: {p.skill_requirements.length} skills · Allocations:{' '}
                  {p.assignments.length}
                </div>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => handleLoadRecommendations(p.id)}
                >
                  AI Employee Recommendations
                </Button>
                {p.assignments.length > 0 && (
                  <div className="space-y-1.5 pt-2 border-t">
                    <p className="text-xs font-medium text-muted-foreground">Team Allocations</p>
                    {p.assignments.map((a) => (
                      <div key={a.id} className="flex items-center justify-between gap-2 text-xs">
                        <span>
                          {a.employee_name} ({a.allocation_percentage}%) · <strong>{a.status}</strong>
                        </span>
                        {a.status === 'proposed' && (
                          <div className="flex gap-1">
                            <Button
                              type="button"
                              size="sm"
                              onClick={() => handleDecision(a.id, 'approve')}
                            >
                              Approve
                            </Button>
                            <Button
                              type="button"
                              size="sm"
                              variant="outline"
                              onClick={() => handleDecision(a.id, 'reject')}
                            >
                              Reject
                            </Button>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {selectedProjectId && (
        <Card>
          <CardHeader>
            <CardTitle>AI Recommended Candidates (Advisory — Manager Approval Required)</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {feedback && <p className="text-xs font-medium text-primary">{feedback}</p>}
            {recLoading ? (
              <p className="text-sm text-muted-foreground">Computing semantic skill matches...</p>
            ) : recommendations.length === 0 ? (
              <p className="text-sm text-muted-foreground">No active employees found in tenant.</p>
            ) : (
              recommendations.map((rec) => (
                <div
                  key={rec.employee_id}
                  className="flex flex-col gap-2 rounded-md border p-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div>
                    <p className="text-sm font-medium">
                      {rec.employee_name} ({rec.employee_code}) · {rec.job_title || 'Specialist'}
                    </p>
                    <p className="text-xs text-muted-foreground">{rec.rationale}</p>
                    <p className="text-xs text-muted-foreground">
                      Matched: {rec.matched_skills.join(', ') || 'None'}
                      {rec.missing_skills.length > 0
                        ? ` · Missing: ${rec.missing_skills.join(', ')}`
                        : ''}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant="outline">{rec.availability_percentage}% free</Badge>
                    <Badge>{rec.match_score}% match</Badge>
                    <Button type="button" size="sm" onClick={() => handlePropose(rec.employee_id)}>
                      Propose 50%
                    </Button>
                  </div>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
