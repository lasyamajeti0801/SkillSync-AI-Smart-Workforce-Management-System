import { useEffect, useState, type FormEvent } from 'react'
import { employeeService } from '@/services/employeeService'
import type { DepartmentRecord, TeamRecord } from '@/types/employee'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function TeamsPage() {
  const [teams, setTeams] = useState<TeamRecord[]>([])
  const [departments, setDepartments] = useState<DepartmentRecord[]>([])
  const [name, setName] = useState('')
  const [department, setDepartment] = useState('')
  const [description, setDescription] = useState('')
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([employeeService.listTeams(), employeeService.listDepartments()]).then(
      ([teamsRes, deptsRes]) => {
        if (!active) return
        setTeams(teamsRes.results)
        setDepartments(deptsRes.results)
        if (!department && deptsRes.results.length > 0) {
          setDepartment(deptsRes.results[0].id)
        }
      },
    )
    return () => {
      active = false
    }
  }, [tick, department])

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault()
    if (!department) return
    await employeeService.createTeam({ name, department, description })
    setName('')
    setDescription('')
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Team Management</h1>
      <Card>
        <CardHeader>
          <CardTitle>Create Team</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCreate} className="grid grid-cols-1 gap-3 sm:grid-cols-4">
            <Input
              placeholder="Team name"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <select
              aria-label="Department"
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              className="h-10 rounded-md border border-input bg-background px-3 text-sm"
            >
              {departments.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
            <Input
              placeholder="Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
            <Button type="submit" disabled={!department}>
              Create Team
            </Button>
          </form>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {teams.map((t) => (
          <Card key={t.id}>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>{t.name}</CardTitle>
              <Badge variant="secondary">{t.member_count ?? 0} members</Badge>
            </CardHeader>
            <CardContent className="space-y-1 text-sm">
              <p className="text-muted-foreground">Department: {t.department_name || '—'}</p>
              <p className="text-muted-foreground">Lead: {t.lead_name || 'Unassigned'}</p>
              {t.description && <p className="text-xs text-muted-foreground">{t.description}</p>}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
