import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import { apiClient } from '@/services/api'
import type { RootState } from '@/store'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

interface CareerPathItem {
  id: string
  role_title: string
  department_name: string
  seniority_level: string
  min_years_experience: string
  required_skills: Array<{ skill_name: string; minimum_proficiency: number }>
}

interface CareerRec {
  path_id: string
  role_title: string
  seniority_level: string
  readiness_score: number
  missing_skills: string[]
  milestones: string[]
}

export function CareerRoadmapPage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const canCreatePath = ['super_admin', 'org_admin', 'hr_manager', 'training_coordinator'].includes(
    user?.role || '',
  )
  const [paths, setPaths] = useState<CareerPathItem[]>([])
  const [recs, setRecs] = useState<CareerRec[]>([])
  const [roleTitle, setRoleTitle] = useState('')
  const [skillsCsv, setSkillsCsv] = useState('')
  const [goalInput, setGoalInput] = useState('')
  const [loading, setLoading] = useState(true)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    apiClient
      .get<{ results: CareerPathItem[] }>('/careers/paths/')
      .then((res) => {
        if (active) setPaths(res.data.results)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tick])

  const handleAddPath = async (e: FormEvent) => {
    e.preventDefault()
    const required_skills = skillsCsv
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((skill_name) => ({ skill_name, minimum_proficiency: 4 }))
    await apiClient.post('/careers/paths/', {
      role_title: roleTitle,
      required_skills,
    })
    setRoleTitle('')
    setSkillsCsv('')
    setTick((t) => t + 1)
  }

  const handleGenerate = async (e: FormEvent) => {
    e.preventDefault()
    const res = await apiClient.post<{ recommendations: CareerRec[] }>(
      '/careers/roadmaps/recommend/',
      { career_goal: goalInput },
    )
    setRecs(res.data.recommendations)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Career Paths &amp; Roadmaps</h1>
        <p className="text-sm text-muted-foreground">
          Explore role readiness, competency prerequisites, and personalized growth milestones
        </p>
      </div>

      {canCreatePath && (
        <Card>
          <CardHeader>
            <CardTitle>Define Career Role Blueprint</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleAddPath} className="grid grid-cols-1 gap-3 sm:grid-cols-3">
              <Input
                placeholder="Target role title"
                required
                value={roleTitle}
                onChange={(e) => setRoleTitle(e.target.value)}
              />
              <Input
                placeholder="Required skills (comma-separated)"
                required
                value={skillsCsv}
                onChange={(e) => setSkillsCsv(e.target.value)}
              />
              <Button type="submit">Save Role Path</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Generate Personalized Career Roadmap</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleGenerate} className="flex flex-wrap gap-2">
            <Input
              placeholder="Your career objective (e.g. Principal Cloud Architect)"
              value={goalInput}
              onChange={(e) => setGoalInput(e.target.value)}
              className="flex-1"
            />
            <Button type="submit">Evaluate My Readiness</Button>
          </form>
        </CardContent>
      </Card>

      {recs.length > 0 && (
        <div className="space-y-3">
          {recs.map((r) => (
            <Card key={r.path_id}>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle className="text-base">
                  {r.role_title} ({r.seniority_level})
                </CardTitle>
                <Badge>{r.readiness_score}% readiness</Badge>
              </CardHeader>
              <CardContent className="space-y-1 text-xs text-muted-foreground">
                <p>Missing skills: {r.missing_skills.join(', ') || 'None — ready now!'}</p>
                <ul className="list-disc pl-4">
                  {r.milestones.map((m) => (
                    <li key={m}>{m}</li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading career paths...</p>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {paths.map((p) => (
            <Card key={p.id}>
              <CardHeader>
                <CardTitle className="text-base">{p.role_title}</CardTitle>
              </CardHeader>
              <CardContent className="text-xs text-muted-foreground">
                Level: {p.seniority_level} · Min Experience: {p.min_years_experience} yrs
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
