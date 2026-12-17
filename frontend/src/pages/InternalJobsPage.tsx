import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import { apiClient } from '@/services/api'
import type { RootState } from '@/store'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

interface InternalJob {
  id: string
  title: string
  code: string
  department_name: string
  employment_type: string
  required_skills: Array<string | { skill_name: string }>
  min_experience_years: string
  is_open: boolean
}

interface JobApplicationItem {
  id: string
  job_code: string
  job_title: string
  employee_name: string
  match_score: number
  status: string
}

export function InternalJobsPage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const canPost = ['super_admin', 'org_admin', 'hr_manager', 'project_manager'].includes(
    user?.role || '',
  )
  const [jobs, setJobs] = useState<InternalJob[]>([])
  const [applications, setApplications] = useState<JobApplicationItem[]>([])
  const [title, setTitle] = useState('')
  const [code, setCode] = useState('')
  const [departmentName, setDepartmentName] = useState('')
  const [skillsCsv, setSkillsCsv] = useState('')
  const [notice, setNotice] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([
      apiClient.get<{ results: InternalJob[] }>('/careers/jobs/'),
      apiClient.get<{ results: JobApplicationItem[] }>('/careers/applications/'),
    ])
      .then(([jobsRes, appsRes]) => {
        if (active) {
          setJobs(jobsRes.data.results)
          setApplications(appsRes.data.results)
        }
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
    const required_skills = skillsCsv
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
    await apiClient.post('/careers/jobs/', {
      title,
      code,
      department_name: departmentName,
      required_skills,
    })
    setTitle('')
    setCode('')
    setDepartmentName('')
    setSkillsCsv('')
    setTick((t) => t + 1)
  }

  const handleApply = async (jobId: string) => {
    setNotice(null)
    try {
      const res = await apiClient.post<{ match_score: number }>(`/careers/jobs/${jobId}/apply/`, {
        cover_note: 'Interested in internal mobility transfer.',
      })
      setNotice(`Application submitted (Skill Match: ${res.data.match_score}%).`)
      setTick((t) => t + 1)
    } catch {
      setNotice('Could not submit application (already applied or profile missing).')
    }
  }

  const handleStatusChange = async (appId: string, nextStatus: string) => {
    await apiClient.post(`/careers/applications/${appId}/update_status/`, { status: nextStatus })
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Internal Job Portal</h1>
        <p className="text-sm text-muted-foreground">
          Discover open internal roles matched to your verified skills and career trajectory
        </p>
      </div>

      {canPost && (
        <Card>
          <CardHeader>
            <CardTitle>Publish Internal Job Opening</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-1 gap-3 sm:grid-cols-5">
              <Input
                placeholder="Role title"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
              <Input
                placeholder="Code (e.g. JOB-101)"
                required
                value={code}
                onChange={(e) => setCode(e.target.value.toUpperCase())}
              />
              <Input
                placeholder="Department"
                value={departmentName}
                onChange={(e) => setDepartmentName(e.target.value)}
              />
              <Input
                placeholder="Skills (Python, React)"
                value={skillsCsv}
                onChange={(e) => setSkillsCsv(e.target.value)}
              />
              <Button type="submit">Post Role</Button>
            </form>
          </CardContent>
        </Card>
      )}

      {notice && <p className="text-xs font-medium text-primary">{notice}</p>}

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading open positions...</p>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {jobs.map((job) => (
            <Card key={job.id}>
              <CardHeader className="flex flex-row items-center justify-between gap-2">
                <div>
                  <CardTitle className="text-base">{job.title}</CardTitle>
                  <p className="text-xs text-muted-foreground">
                    {job.code} · {job.department_name || 'General'} · Min {job.min_experience_years}{' '}
                    yrs
                  </p>
                </div>
                <Badge>{job.is_open ? 'Open' : 'Closed'}</Badge>
              </CardHeader>
              <CardContent className="flex items-center justify-between text-xs text-muted-foreground">
                <span>
                  Skills:{' '}
                  {job.required_skills
                    .map((s) => (typeof s === 'string' ? s : s.skill_name))
                    .join(', ') || 'General'}
                </span>
                {job.is_open && (
                  <Button type="button" size="sm" onClick={() => handleApply(job.id)}>
                    Apply Internally
                  </Button>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {applications.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Internal Applications</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {applications.map((app) => (
              <div
                key={app.id}
                className="flex flex-col gap-2 rounded-md border p-3 text-sm sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <p className="font-medium">
                    {app.job_code} · {app.job_title} ({app.employee_name})
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Skill Match: {app.match_score}% · Status: {app.status}
                  </p>
                </div>
                {canPost && app.status === 'submitted' && (
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      size="sm"
                      onClick={() => handleStatusChange(app.id, 'shortlisted')}
                    >
                      Shortlist
                    </Button>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => handleStatusChange(app.id, 'declined')}
                    >
                      Decline
                    </Button>
                  </div>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
