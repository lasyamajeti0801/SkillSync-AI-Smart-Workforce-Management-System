import { useState, type FormEvent } from 'react'
import { employeeService } from '@/services/employeeService'
import type { DepartmentRecord, EmployeeRecord, EmploymentStatus } from '@/types/employee'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

interface EmployeeRegistrationFormProps {
  departments?: DepartmentRecord[]
  initialEmployee?: EmployeeRecord | null
  onSuccess?: (employee: EmployeeRecord) => void
  onCancel?: () => void
}

export function EmployeeRegistrationForm({
  departments = [],
  initialEmployee,
  onSuccess,
  onCancel,
}: EmployeeRegistrationFormProps) {
  const [firstName, setFirstName] = useState(initialEmployee?.first_name ?? '')
  const [lastName, setLastName] = useState(initialEmployee?.last_name ?? '')
  const [email, setEmail] = useState(initialEmployee?.email ?? '')
  const [jobTitle, setJobTitle] = useState(initialEmployee?.job_title ?? '')
  const [department, setDepartment] = useState(initialEmployee?.department ?? '')
  const [status, setStatus] = useState<EmploymentStatus>(
    initialEmployee?.employment_status ?? 'active',
  )
  const [experience, setExperience] = useState(
    String(initialEmployee?.years_of_experience ?? '1.0'),
  )
  const [availability, setAvailability] = useState(
    String(initialEmployee?.availability_percentage ?? '100'),
  )
  const [qualification, setQualification] = useState(
    initialEmployee?.profile?.highest_qualification ?? '',
  )
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setSubmitting(true)
    setError(null)
    try {
      const payload = {
        first_name: firstName.trim(),
        last_name: lastName.trim(),
        email: email.trim(),
        job_title: jobTitle.trim(),
        department: department || null,
        employment_status: status,
        years_of_experience: Number(experience) || 0,
        availability_percentage: Math.min(100, Math.max(0, Number(availability) || 0)),
        profile: { highest_qualification: qualification.trim() },
      }
      const saved = initialEmployee
        ? await employeeService.update(initialEmployee.id, payload)
        : await employeeService.create(payload)
      onSuccess?.(saved)
    } catch {
      setError('Failed to save employee record. Check email uniqueness and field values.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && (
        <div role="alert" className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
          {error}
        </div>
      )}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div className="space-y-1">
          <label htmlFor="emp-first" className="text-sm font-medium">
            First Name
          </label>
          <Input
            id="emp-first"
            required
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
          />
        </div>
        <div className="space-y-1">
          <label htmlFor="emp-last" className="text-sm font-medium">
            Last Name
          </label>
          <Input
            id="emp-last"
            required
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div className="space-y-1">
          <label htmlFor="emp-email" className="text-sm font-medium">
            Work Email
          </label>
          <Input
            id="emp-email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </div>
        <div className="space-y-1">
          <label htmlFor="emp-title" className="text-sm font-medium">
            Job Title
          </label>
          <Input
            id="emp-title"
            required
            value={jobTitle}
            onChange={(e) => setJobTitle(e.target.value)}
          />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <div className="space-y-1">
          <label htmlFor="emp-dept" className="text-sm font-medium">
            Department
          </label>
          <select
            id="emp-dept"
            value={department}
            onChange={(e) => setDepartment(e.target.value)}
            className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
          >
            <option value="">Unassigned</option>
            {departments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>
        <div className="space-y-1">
          <label htmlFor="emp-status" className="text-sm font-medium">
            Employment Status
          </label>
          <select
            id="emp-status"
            value={status}
            onChange={(e) => setStatus(e.target.value as EmploymentStatus)}
            className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
          >
            <option value="active">Active</option>
            <option value="probation">Probation</option>
            <option value="on_leave">On Leave</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>
        <div className="space-y-1">
          <label htmlFor="emp-qual" className="text-sm font-medium">
            Highest Qualification
          </label>
          <Input
            id="emp-qual"
            value={qualification}
            onChange={(e) => setQualification(e.target.value)}
            placeholder="B.S. / M.Sc."
          />
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <div className="space-y-1">
          <label htmlFor="emp-exp" className="text-sm font-medium">
            Years of Experience
          </label>
          <Input
            id="emp-exp"
            type="number"
            step="0.5"
            min="0"
            value={experience}
            onChange={(e) => setExperience(e.target.value)}
          />
        </div>
        <div className="space-y-1">
          <label htmlFor="emp-avail" className="text-sm font-medium">
            Availability (%)
          </label>
          <Input
            id="emp-avail"
            type="number"
            min="0"
            max="100"
            value={availability}
            onChange={(e) => setAvailability(e.target.value)}
          />
        </div>
      </div>

      <div className="flex justify-end gap-2">
        {onCancel && (
          <Button type="button" variant="outline" onClick={onCancel}>
            Cancel
          </Button>
        )}
        <Button type="submit" disabled={submitting}>
          {submitting
            ? 'Saving...'
            : initialEmployee
              ? 'Update Employee'
              : 'Register Employee'}
        </Button>
      </div>
    </form>
  )
}
