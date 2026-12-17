import { useEffect, useState } from 'react'
import { employeeService } from '@/services/employeeService'
import { skillService } from '@/services/skillService'
import type { DepartmentRecord } from '@/types/employee'
import type { SkillMatrixData } from '@/types/skill'
import { Card, CardContent, CardHeader } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

function cellColor(level: number | undefined): string {
  switch (level) {
    case 5:
      return 'bg-emerald-600 text-white'
    case 4:
      return 'bg-emerald-400 text-slate-900'
    case 3:
      return 'bg-sky-400 text-slate-900'
    case 2:
      return 'bg-amber-300 text-slate-900'
    case 1:
      return 'bg-rose-200 text-slate-900'
    default:
      return 'bg-muted text-muted-foreground'
  }
}

export function SkillMatrixPage() {
  const [matrix, setMatrix] = useState<SkillMatrixData>({ skills: [], rows: [] })
  const [departments, setDepartments] = useState<DepartmentRecord[]>([])
  const [selectedDept, setSelectedDept] = useState('')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    Promise.all([
      skillService.getMatrix(selectedDept || undefined),
      employeeService.listDepartments(),
    ])
      .then(([matrixData, deptData]) => {
        if (!active) return
        setMatrix(matrixData)
        setDepartments(deptData.results)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [selectedDept])

  const filteredRows = matrix.rows.filter((r) =>
    r.employee_name.toLowerCase().includes(search.trim().toLowerCase()),
  )

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Interactive Skill Matrix</h1>
          <p className="text-sm text-muted-foreground">
            Proficiency heatmap across employees and organizational competencies (L1–L5)
          </p>
        </div>
      </div>

      <Card>
        <CardHeader className="flex flex-row flex-wrap items-center gap-3">
          <Input
            aria-label="Filter employees"
            placeholder="Filter by employee name..."
            className="flex-1 min-w-[200px]"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            aria-label="Filter by department"
            value={selectedDept}
            onChange={(e) => setSelectedDept(e.target.value)}
            className="h-10 rounded-md border border-input bg-background px-3 text-sm"
          >
            <option value="">All Departments</option>
            {departments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-sm text-muted-foreground">Loading skill matrix...</p>
          ) : matrix.skills.length === 0 ? (
            <p className="text-sm text-muted-foreground">No skills cataloged yet.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-xs">
                <thead>
                  <tr className="border-b">
                    <th className="py-2 pr-4 text-left">Employee</th>
                    {matrix.skills.map((s) => (
                      <th key={s.id} className="px-2 py-2 text-center font-medium">
                        {s.name}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {filteredRows.map((row) => (
                    <tr key={row.employee_id}>
                      <td className="py-2 pr-4 font-medium whitespace-nowrap">
                        {row.employee_name}
                        <span className="ml-1 text-muted-foreground">({row.employee_code})</span>
                      </td>
                      {matrix.skills.map((s) => {
                        const lvl = row.levels[s.id]
                        return (
                          <td key={s.id} className="p-1 text-center">
                            <span
                              title={lvl ? `Level ${lvl}` : 'Unmapped'}
                              className={`inline-block min-w-[2.2rem] rounded px-1.5 py-1 font-semibold ${cellColor(lvl)}`}
                            >
                              {lvl ? `L${lvl}` : '—'}
                            </span>
                          </td>
                        )
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
