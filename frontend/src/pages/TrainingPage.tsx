import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import type { RootState } from '@/store'
import { trainingService } from '@/services/trainingService'
import type { CourseLevel, TrainingCourseRecord } from '@/types/training'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function TrainingPage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const canManage = ['super_admin', 'org_admin', 'hr_manager', 'training_coordinator'].includes(
    user?.role || '',
  )
  const [courses, setCourses] = useState<TrainingCourseRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [title, setTitle] = useState('')
  const [code, setCode] = useState('')
  const [category, setCategory] = useState('Engineering')
  const [level, setLevel] = useState<CourseLevel>('intermediate')
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    trainingService
      .listCourses()
      .then((res) => {
        if (active) setCourses(res.results)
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
    await trainingService.createCourse({
      title,
      code,
      category,
      level,
      duration_hours: 6,
    })
    setTitle('')
    setCode('')
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Learning &amp; Course Catalog</h1>
        <p className="text-sm text-muted-foreground">
          Skill-aligned training programs, workshops, and learning schedules
        </p>
      </div>

      {canManage && (
        <Card>
          <CardHeader>
            <CardTitle>Create Training Course</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-1 gap-3 sm:grid-cols-5">
              <Input
                placeholder="Course title"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
              <Input
                placeholder="Code (e.g. CRS-101)"
                required
                value={code}
                onChange={(e) => setCode(e.target.value.toUpperCase())}
              />
              <Input
                placeholder="Category"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              />
              <select
                aria-label="Course level"
                value={level}
                onChange={(e) => setLevel(e.target.value as CourseLevel)}
                className="h-10 rounded-md border border-input bg-background px-3 text-sm"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
              <Button type="submit">Add Course</Button>
            </form>
          </CardContent>
        </Card>
      )}

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading training courses...</p>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {courses.map((course) => (
            <Card key={course.id}>
              <CardHeader>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <CardTitle className="text-base">{course.title}</CardTitle>
                    <p className="text-xs text-muted-foreground">
                      {course.code} · {course.category} · {course.duration_hours}h
                    </p>
                  </div>
                  <Badge variant="outline">{course.level}</Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-2 text-xs text-muted-foreground">
                <p>Skills: {course.target_skill_names.join(', ') || 'General'}</p>
                <p>
                  Enrollments: {course.enrollment_count} ({course.completed_count} completed)
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
