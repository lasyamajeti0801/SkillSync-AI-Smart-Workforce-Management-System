import { useEffect, useState, type FormEvent } from 'react'
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { employeeService } from '@/services/employeeService'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

interface DepartmentMetric {
  id: string
  name: string
  code: string
  manager_name: string | null
  headcount: number
  avg_experience: number
  avg_availability: number
}

export function DepartmentsPage() {
  const [departments, setDepartments] = useState<DepartmentMetric[]>([])
  const [name, setName] = useState('')
  const [code, setCode] = useState('')
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(true)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    employeeService
      .getDepartmentAnalytics()
      .then((data) => {
        if (active) setDepartments(data)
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
    await employeeService.createDepartment({ name, code, description })
    setName('')
    setCode('')
    setDescription('')
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold tracking-tight">Department Management</h1>

      <Card>
        <CardHeader>
          <CardTitle>Create Department</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleCreate} className="grid grid-cols-1 gap-3 sm:grid-cols-4">
            <Input
              placeholder="Department name"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              placeholder="Code (e.g. ENG)"
              required
              value={code}
              onChange={(e) => setCode(e.target.value.toUpperCase())}
            />
            <Input
              placeholder="Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
            <Button type="submit">Create Department</Button>
          </form>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Departments Overview</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <p className="text-sm text-muted-foreground">Loading departments...</p>
            ) : (
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-muted-foreground">
                    <th className="py-2">Code</th>
                    <th className="py-2">Name</th>
                    <th className="py-2">Manager</th>
                    <th className="py-2">Headcount</th>
                    <th className="py-2">Avg Avail</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {departments.map((d) => (
                    <tr key={d.id}>
                      <td className="py-2 font-mono text-xs">{d.code}</td>
                      <td className="py-2 font-medium">{d.name}</td>
                      <td className="py-2">{d.manager_name || 'Unassigned'}</td>
                      <td className="py-2">{d.headcount}</td>
                      <td className="py-2">{d.avg_availability}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Headcount by Department</CardTitle>
          </CardHeader>
          <CardContent className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={departments}>
                <XAxis dataKey="code" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="headcount" fill="#2563eb" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
