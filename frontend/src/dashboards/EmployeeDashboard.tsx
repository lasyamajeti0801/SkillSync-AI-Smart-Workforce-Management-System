import { useEffect, useState, type ChangeEvent, type FormEvent } from 'react'
import { employeeService } from '@/services/employeeService'
import type { EmployeeRecord, WorkMode } from '@/types/employee'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function EmployeeDashboard() {
  const [employee, setEmployee] = useState<EmployeeRecord | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [careerGoal, setCareerGoal] = useState('')
  const [workMode, setWorkMode] = useState<WorkMode>('hybrid')
  const [qualification, setQualification] = useState('')
  const [savedNotice, setSavedNotice] = useState<string | null>(null)
  const [parsedResume, setParsedResume] = useState<{
    id: string
    skills: string[]
    highest_qualification: string
  } | null>(null)
  const [resumeStatus, setResumeStatus] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    employeeService
      .getMe()
      .then((data) => {
        if (!active) return
        setEmployee(data)
        setCareerGoal(data.profile?.career_goal ?? '')
        setWorkMode(data.profile?.preferred_work_mode ?? 'hybrid')
        setQualification(data.profile?.highest_qualification ?? '')
        setError(null)
      })
      .catch(() => {
        if (!active) return
        setError('No employee profile is linked to your account yet. Contact HR to complete onboarding.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const handleSaveProfile = async (e: FormEvent) => {
    e.preventDefault()
    setSavedNotice(null)
    const updated = await employeeService.updateMe({
      career_goal: careerGoal,
      preferred_work_mode: workMode,
      highest_qualification: qualification,
    })
    setEmployee(updated)
    setSavedNotice('Profile preferences updated.')
  }

  const handleResumeUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file || !employee) return
    setResumeStatus('Parsing resume with AI...')
    try {
      const res = await employeeService.uploadResume(employee.id, file)
      setParsedResume({
        id: res.id,
        skills: res.parsed_payload.skills.map((s) => s.name),
        highest_qualification: res.parsed_payload.highest_qualification,
      })
      setResumeStatus(`Extracted ${res.parsed_payload.skills.length} skills. Review & verify below.`)
    } catch {
      setResumeStatus('Resume upload failed. Ensure .pdf or .docx under 10 MB.')
    }
  }

  const handleVerifyResume = async () => {
    if (!employee || !parsedResume) return
    await employeeService.verifyResume(employee.id, {
      resume_id: parsedResume.id,
      skills: parsedResume.skills,
      highest_qualification: parsedResume.highest_qualification,
    })
    setResumeStatus('Verified skills and qualification synced to your profile.')
    setParsedResume(null)
  }

  if (loading) {
    return <div className="p-6 text-sm text-muted-foreground">Loading employee profile...</div>
  }

  if (error || !employee) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Employee Profile</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">{error}</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">{employee.full_name}</h1>
          <p className="text-sm text-muted-foreground">
            {employee.employee_code} · {employee.job_title} ·{' '}
            {employee.department_name || 'General'}
          </p>
        </div>
        <Badge>{employee.employment_status}</Badge>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Experience</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">
            {employee.years_of_experience} yrs
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Availability</CardTitle>
          </CardHeader>
          <CardContent className="text-2xl font-bold">
            {employee.availability_percentage}%
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm text-muted-foreground">Manager</CardTitle>
          </CardHeader>
          <CardContent className="text-lg font-semibold">
            {employee.manager_name || 'Unassigned'}
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Career &amp; Qualification Profile</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSaveProfile} className="space-y-3">
              {savedNotice && <div className="rounded-md bg-secondary p-2 text-xs">{savedNotice}</div>}
              <div className="space-y-1">
                <label htmlFor="prof-qual" className="text-sm font-medium">
                  Highest Qualification
                </label>
                <Input
                  id="prof-qual"
                  value={qualification}
                  onChange={(e) => setQualification(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <label htmlFor="prof-goal" className="text-sm font-medium">
                  Career Goal
                </label>
                <Input
                  id="prof-goal"
                  value={careerGoal}
                  onChange={(e) => setCareerGoal(e.target.value)}
                />
              </div>
              <div className="space-y-1">
                <label htmlFor="prof-mode" className="text-sm font-medium">
                  Preferred Work Mode
                </label>
                <select
                  id="prof-mode"
                  value={workMode}
                  onChange={(e) => setWorkMode(e.target.value as WorkMode)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                >
                  <option value="hybrid">Hybrid</option>
                  <option value="remote">Remote</option>
                  <option value="onsite">On-site</option>
                </select>
              </div>
              <Button type="submit">Save Preferences</Button>
            </form>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Employment History</CardTitle>
          </CardHeader>
          <CardContent>
            {employee.employment_history && employee.employment_history.length > 0 ? (
              <ul className="space-y-3">
                {employee.employment_history.map((entry) => (
                  <li key={entry.id} className="border-l-2 border-primary pl-3 text-sm">
                    <div className="font-semibold">{entry.role_title}</div>
                    <div className="text-muted-foreground">
                      {entry.company_name} · {entry.start_date} –{' '}
                      {entry.is_current ? 'Present' : entry.end_date || 'N/A'}
                    </div>
                    {entry.summary && <p className="mt-1 text-xs text-muted-foreground">{entry.summary}</p>}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-muted-foreground">No prior employment history recorded.</p>
            )}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>AI Resume Parser &amp; Skill Verification</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <input
            type="file"
            accept=".pdf,.docx"
            aria-label="Upload PDF or DOCX resume"
            onChange={handleResumeUpload}
          />
          {resumeStatus && <p className="text-xs text-muted-foreground">{resumeStatus}</p>}
          {parsedResume && (
            <div className="space-y-3 rounded-md border p-3">
              <div className="flex flex-wrap gap-1.5">
                {parsedResume.skills.map((sk) => (
                  <Badge key={sk} variant="secondary">
                    {sk}
                  </Badge>
                ))}
              </div>
              <Button type="button" size="sm" onClick={handleVerifyResume}>
                Verify &amp; Sync Extracted Skills
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
