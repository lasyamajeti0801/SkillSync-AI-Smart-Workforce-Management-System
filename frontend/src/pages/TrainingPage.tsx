import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import type { RootState } from '@/store'
import { trainingService } from '@/services/trainingService'
import type {
  CourseLevel,
  CourseRecommendation,
  TrainingCourseRecord,
  TrainingEnrollmentRecord,
} from '@/types/training'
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
  const [enrollments, setEnrollments] = useState<TrainingEnrollmentRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [title, setTitle] = useState('')
  const [code, setCode] = useState('')
  const [category, setCategory] = useState('Engineering')
  const [level, setLevel] = useState<CourseLevel>('intermediate')
  const [feedbackMsg, setFeedbackMsg] = useState<string | null>(null)
  const [recommendations, setRecommendations] = useState<CourseRecommendation[]>([])
  const [generatedPathTitle, setGeneratedPathTitle] = useState<string | null>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([trainingService.listCourses(), trainingService.listEnrollments()])
      .then(([coursesRes, enrollRes]) => {
        if (active) {
          setCourses(coursesRes.results)
          setEnrollments(enrollRes.results)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tick])

  const handleEnroll = async (courseId: string) => {
    setFeedbackMsg(null)
    try {
      await trainingService.enroll(courseId)
      setFeedbackMsg('Enrolled in course successfully.')
      setTick((t) => t + 1)
    } catch {
      setFeedbackMsg('Could not complete enrollment (already enrolled or missing employee profile).')
    }
  }

  const handleLoadRecommendations = async () => {
    const res = await trainingService.getRecommendations()
    setRecommendations(res.recommendations)
  }

  const handleGeneratePath = async () => {
    try {
      const pathRes = await trainingService.generateLearningPath('Senior AI Engineer')
      setGeneratedPathTitle(
        `Created learning path: ${pathRes.title} (${(pathRes.ordered_courses || []).length} courses)`,
      )
    } catch {
      setFeedbackMsg('Employee profile required to generate a personalized learning path.')
    }
  }

  const handleProgress = async (enrollmentId: string, targetPct: number) => {
    await trainingService.updateProgress(enrollmentId, targetPct)
    setFeedbackMsg(targetPct >= 100 ? 'Course completed and skills updated!' : 'Progress saved.')
    setTick((t) => t + 1)
  }

  const handleFeedback = async (enrollmentId: string) => {
    await trainingService.submitFeedback(enrollmentId, {
      rating: 5,
      effectiveness_score: 5,
      comments: 'Practical and directly useful.',
    })
    setFeedbackMsg('Thank you! Training effectiveness feedback recorded.')
  }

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
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Learning &amp; Course Catalog</h1>
            <p className="text-sm text-muted-foreground">
              Skill-aligned training programs, workshops, and learning schedules
            </p>
          </div>
          <div className="flex gap-2">
            <Button type="button" variant="outline" onClick={handleLoadRecommendations}>
              AI Course Picks
            </Button>
            <Button type="button" onClick={handleGeneratePath}>
              Generate Learning Path
            </Button>
          </div>
        </div>
        {generatedPathTitle && (
          <p className="mt-2 text-xs font-medium text-primary">{generatedPathTitle}</p>
        )}
      </div>

      {recommendations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Recommended Courses for Your Skill Gaps</CardTitle>
          </CardHeader>
          <CardContent className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {recommendations.map((rec) => (
              <div key={rec.course_id} className="rounded-md border p-3 text-sm">
                <div className="flex items-center justify-between">
                  <p className="font-medium">
                    {rec.code} · {rec.title}
                  </p>
                  <Badge>{rec.relevance_score}% match</Badge>
                </div>
                <p className="mt-1 text-xs text-muted-foreground">{rec.rationale}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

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
                {enrollments.some((en) => en.course === course.id) ? (
                  <Badge>Enrolled</Badge>
                ) : (
                  <Button type="button" size="sm" onClick={() => handleEnroll(course.id)}>
                    Enroll Now
                  </Button>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {feedbackMsg && <p className="text-sm font-medium text-primary">{feedbackMsg}</p>}

      {enrollments.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Active Enrollments</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {enrollments.map((en) => (
              <div
                key={en.id}
                className="flex flex-col gap-2 rounded-md border p-3 text-sm sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <p className="font-medium">
                    {en.course_code} · {en.course_title}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Learner: {en.employee_name} · Status: {en.status}
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <Badge variant="outline">{en.progress_percentage}%</Badge>
                  {en.progress_percentage < 100 ? (
                    <>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        onClick={() =>
                          handleProgress(en.id, Math.min(100, en.progress_percentage + 25))
                        }
                      >
                        +25%
                      </Button>
                      <Button
                        type="button"
                        size="sm"
                        onClick={() => handleProgress(en.id, 100)}
                      >
                        Complete
                      </Button>
                    </>
                  ) : (
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => handleFeedback(en.id)}
                    >
                      Rate 5★
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
