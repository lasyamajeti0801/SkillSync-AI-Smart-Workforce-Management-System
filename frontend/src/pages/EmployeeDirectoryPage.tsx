import { useEffect, useState, type ChangeEvent } from 'react'
import { useSelector } from 'react-redux'
import { Plus, Search, Upload } from 'lucide-react'
import type { RootState } from '@/store'
import { employeeService } from '@/services/employeeService'
import type { EmployeeRecord } from '@/types/employee'
import { EmployeeRegistrationForm } from '@/features/employees/EmployeeRegistrationForm'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function EmployeeDirectoryPage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const canEdit = user?.role === 'org_admin' || user?.role === 'hr_manager' || user?.role === 'super_admin'

  const [employees, setEmployees] = useState<EmployeeRecord[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [ordering, setOrdering] = useState('last_name')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showModal, setShowModal] = useState(false)
  const [editingEmployee, setEditingEmployee] = useState<EmployeeRecord | null>(null)
  const [reloadTick, setReloadTick] = useState(0)
  const [importSummary, setImportSummary] = useState<string | null>(null)

  const handleBulkUpload = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    try {
      const res = await employeeService.importEmployees(file)
      setImportSummary(
        `Imported ${res.created_count} employee(s), skipped ${res.skipped_count} row(s).`,
      )
      setReloadTick((t) => t + 1)
    } catch {
      setError('Bulk import failed. Verify .csv or .xlsx format.')
    }
  }

  useEffect(() => {
    let active = true
    employeeService
      .list({
        page,
        search: search || undefined,
        employment_status: statusFilter || undefined,
        ordering,
      })
      .then((data) => {
        if (!active) return
        setEmployees(data.results)
        setTotal(data.count)
        setError(null)
      })
      .catch(() => {
        if (!active) return
        setError('Unable to load employee directory.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [page, search, statusFilter, ordering, reloadTick])

  const openCreateModal = () => {
    setEditingEmployee(null)
    setShowModal(true)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Employee Directory</h1>
          <p className="text-sm text-muted-foreground">
            {total} workforce records across your organization
          </p>
        </div>
        {canEdit && (
          <div className="flex flex-wrap items-center gap-2">
            <label className="inline-flex cursor-pointer items-center rounded-md border border-input bg-background px-3 py-2 text-sm font-medium hover:bg-accent">
              <Upload className="mr-1.5 h-4 w-4" />
              Import CSV/Excel
              <input
                type="file"
                accept=".csv,.xlsx"
                className="hidden"
                onChange={handleBulkUpload}
              />
            </label>
            <Button onClick={openCreateModal}>
              <Plus className="mr-1.5 h-4 w-4" />
              Add Employee
            </Button>
          </div>
        )}
      </div>

      {importSummary && <div className="rounded-md bg-secondary p-3 text-sm">{importSummary}</div>}

      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center gap-3">
            <div className="relative flex-1 min-w-[220px]">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                aria-label="Search employees"
                placeholder="Search by name, email, code, or role..."
                className="pl-9"
                value={search}
                onChange={(e) => {
                  setPage(1)
                  setSearch(e.target.value)
                }}
              />
            </div>
            <select
              aria-label="Filter by status"
              value={statusFilter}
              onChange={(e) => {
                setPage(1)
                setStatusFilter(e.target.value)
              }}
              className="h-10 rounded-md border border-input bg-background px-3 text-sm"
            >
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="probation">Probation</option>
              <option value="on_leave">On Leave</option>
              <option value="inactive">Inactive</option>
            </select>
            <select
              aria-label="Sort employees"
              value={ordering}
              onChange={(e) => setOrdering(e.target.value)}
              className="h-10 rounded-md border border-input bg-background px-3 text-sm"
            >
              <option value="last_name">Name (A-Z)</option>
              <option value="-years_of_experience">Most Experienced</option>
              <option value="-availability_percentage">Highest Availability</option>
            </select>
          </div>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="py-6 text-center text-sm text-muted-foreground">Loading employees...</p>
          ) : error ? (
            <div role="alert" className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
              {error}
            </div>
          ) : employees.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted-foreground">
              No employees match the current filters.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-muted-foreground">
                    <th className="py-2">Code</th>
                    <th className="py-2">Name</th>
                    <th className="py-2">Role</th>
                    <th className="py-2">Department</th>
                    <th className="py-2">Experience</th>
                    <th className="py-2">Availability</th>
                    <th className="py-2">Status</th>
                    {canEdit && <th className="py-2 text-right">Actions</th>}
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {employees.map((emp) => (
                    <tr key={emp.id}>
                      <td className="py-2 font-mono text-xs">{emp.employee_code}</td>
                      <td className="py-2 font-medium">{emp.full_name}</td>
                      <td className="py-2">{emp.job_title}</td>
                      <td className="py-2">{emp.department_name || '—'}</td>
                      <td className="py-2">{emp.years_of_experience} yrs</td>
                      <td className="py-2">{emp.availability_percentage}%</td>
                      <td className="py-2">
                        <Badge variant={emp.employment_status === 'active' ? 'default' : 'secondary'}>
                          {emp.employment_status}
                        </Badge>
                      </td>
                      {canEdit && (
                        <td className="py-2 text-right">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => {
                              setEditingEmployee(emp)
                              setShowModal(true)
                            }}
                          >
                            Edit
                          </Button>
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <div className="mt-4 flex items-center justify-between text-xs text-muted-foreground">
            <span>Page {page}</span>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                Previous
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={page * 20 >= total}
                onClick={() => setPage((p) => p + 1)}
              >
                Next
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {showModal && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Employee form modal"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
        >
          <Card className="w-full max-w-2xl">
            <CardHeader>
              <CardTitle>{editingEmployee ? 'Edit Employee' : 'Register Employee'}</CardTitle>
            </CardHeader>
            <CardContent>
              <EmployeeRegistrationForm
                initialEmployee={editingEmployee}
                onCancel={() => setShowModal(false)}
                onSuccess={() => {
                  setShowModal(false)
                  setReloadTick((t) => t + 1)
                }}
              />
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
