import { useEffect, useState } from 'react'
import { Bar, BarChart, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { skillService } from '@/services/skillService'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface DeptGapSummary {
  department_id: string
  department_name: string
  department_code: string
  employee_count: number
  average_gap_score: number
  average_readiness_score: number
  top_missing_competencies: Array<{ skill: string; affected_employees: number }>
}

export function SkillGapPage() {
  const [departments, setDepartments] = useState<DeptGapSummary[]>([])
  const [targetLevel, setTargetLevel] = useState(3)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    skillService
      .getDepartmentGapReport(targetLevel)
      .then((res) => {
        if (active) setDepartments(res.departments)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [targetLevel])

  const chartData = departments.map((d) => ({
    code: d.department_code,
    readinessPct: Math.round(d.average_readiness_score * 100),
    gapPct: Math.round(d.average_gap_score * 100),
  }))

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">AI Skill Gap Analytics</h1>
          <p className="text-sm text-muted-foreground">
            Department readiness vs competency deficit against target benchmark L{targetLevel}
          </p>
        </div>
        <select
          aria-label="Benchmark proficiency target"
          value={targetLevel}
          onChange={(e) => setTargetLevel(Number(e.target.value))}
          className="h-10 rounded-md border border-input bg-background px-3 text-sm"
        >
          <option value={2}>Target L2 (Developing)</option>
          <option value={3}>Target L3 (Competent)</option>
          <option value={4}>Target L4 (Proficient)</option>
          <option value={5}>Target L5 (Expert)</option>
        </select>
      </div>

      {loading ? (
        <p className="text-sm text-muted-foreground">Calculating workforce skill gaps...</p>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Department Readiness vs Gap (%)</CardTitle>
            </CardHeader>
            <CardContent className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <XAxis dataKey="code" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="readinessPct" name="Readiness %" fill="#16a34a" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="gapPct" name="Gap %" fill="#dc2626" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Department Competency Deficits</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {departments.length === 0 ? (
                <p className="text-sm text-muted-foreground">No department gap reports available.</p>
              ) : (
                departments.map((d) => (
                  <div key={d.department_id} className="rounded-md border p-3 text-sm space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold">
                        {d.department_name} ({d.employee_count} employees)
                      </span>
                      <Badge variant={d.average_gap_score > 0.35 ? 'destructive' : 'secondary'}>
                        Gap: {Math.round(d.average_gap_score * 100)}%
                      </Badge>
                    </div>
                    <div className="flex flex-wrap gap-1.5">
                      {d.top_missing_competencies.slice(0, 5).map((item) => (
                        <Badge key={item.skill} variant="outline">
                          {item.skill} ({item.affected_employees})
                        </Badge>
                      ))}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
