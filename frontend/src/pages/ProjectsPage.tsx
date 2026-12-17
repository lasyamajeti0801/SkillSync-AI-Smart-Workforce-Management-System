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
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
