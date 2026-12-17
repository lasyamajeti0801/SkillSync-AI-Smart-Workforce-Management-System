import { useEffect, useState } from 'react'
import { employeeService } from '@/services/employeeService'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface DeptNode {
  id: string
  name: string
  code: string
  manager_name: string | null
  teams: Array<{ id: string; name: string; lead_name: string | null }>
  sub_departments: DeptNode[]
}

interface ReportNode {
  id: string
  employee_code: string
  full_name: string
  job_title: string
  department_name: string | null
  direct_reports: ReportNode[]
}

function DepartmentBranch({ node }: { node: DeptNode }) {
  return (
    <div className="ml-4 border-l pl-4 space-y-2">
      <div className="rounded-md border bg-card p-3">
        <div className="flex items-center justify-between gap-2">
          <span className="font-semibold">
            {node.name} <span className="text-xs text-muted-foreground">({node.code})</span>
          </span>
          {node.manager_name && <Badge variant="secondary">Mgr: {node.manager_name}</Badge>}
        </div>
        {node.teams.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {node.teams.map((t) => (
              <Badge key={t.id} variant="outline">
                Team: {t.name}
              </Badge>
            ))}
          </div>
        )}
      </div>
      {node.sub_departments.map((sub) => (
        <DepartmentBranch key={sub.id} node={sub} />
      ))}
    </div>
  )
}

function ReportingBranch({ node }: { node: ReportNode }) {
  return (
    <div className="ml-4 border-l pl-4 space-y-2">
      <div className="rounded-md border bg-card p-3 text-sm">
        <div className="font-semibold">{node.full_name}</div>
        <div className="text-xs text-muted-foreground">
          {node.job_title} · {node.employee_code}
        </div>
      </div>
      {node.direct_reports.map((rep) => (
        <ReportingBranch key={rep.id} node={rep} />
      ))}
    </div>
  )
}

export function OrgChartPage() {
  const [deptTree, setDeptTree] = useState<DeptNode[]>([])
  const [reportTree, setReportTree] = useState<ReportNode[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    employeeService
      .getOrgChart()
      .then((res) => {
        if (!active) return
        setDeptTree(res.department_tree as DeptNode[])
        setReportTree(res.reporting_tree as ReportNode[])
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
      <h1 className="text-2xl font-bold tracking-tight">Organizational Hierarchy</h1>
      {loading ? (
        <p className="text-sm text-muted-foreground">Loading hierarchy...</p>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Department &amp; Team Structure</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {deptTree.length === 0 ? (
                <p className="text-sm text-muted-foreground">No departments configured.</p>
              ) : (
                deptTree.map((root) => <DepartmentBranch key={root.id} node={root} />)
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Reporting Lines</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {reportTree.length === 0 ? (
                <p className="text-sm text-muted-foreground">No employees recorded yet.</p>
              ) : (
                reportTree.map((root) => <ReportingBranch key={root.id} node={root} />)
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
