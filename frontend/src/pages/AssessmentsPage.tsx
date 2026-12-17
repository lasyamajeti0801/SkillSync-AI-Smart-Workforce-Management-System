import { useCallback, useEffect, useState } from 'react'
import { Clock } from 'lucide-react'
import { assessmentService } from '@/services/assessmentService'
import type {
  AssessmentAttemptRecord,
  AssessmentQuestionItem,
  SkillAssessment,
} from '@/types/assessment'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

function formatRemaining(seconds: number): string {
  const clamped = Math.max(0, seconds)
  const mins = Math.floor(clamped / 60)
  const secs = clamped % 60
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
}

export function AssessmentsPage() {
  const [assessments, setAssessments] = useState<SkillAssessment[]>([])
  const [activeAttempt, setActiveAttempt] = useState<AssessmentAttemptRecord | null>(null)
  const [questions, setQuestions] = useState<AssessmentQuestionItem[]>([])
  const [answers, setAnswers] = useState<Record<string, number>>({})
  const [secondsLeft, setSecondsLeft] = useState(0)
  const [lastResult, setLastResult] = useState<AssessmentAttemptRecord | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    assessmentService
      .list()
      .then((res) => {
        if (active) setAssessments(res.results)
      })
      .catch(() => {
        if (active) setError('Unable to load skill assessments.')
      })
    return () => {
      active = false
    }
  }, [])

  const handleSubmit = useCallback(async () => {
    if (!activeAttempt) return
    try {
      const result = await assessmentService.submitAttempt(
        activeAttempt.assessment,
        activeAttempt.id,
        answers,
      )
      setLastResult(result)
      setActiveAttempt(null)
      setQuestions([])
    } catch {
      setError('Could not submit assessment attempt.')
    }
  }, [activeAttempt, answers])

  useEffect(() => {
    if (!activeAttempt) return
    const timer = window.setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          window.clearInterval(timer)
          void handleSubmit()
          return 0
        }
        return prev - 1
      })
    }, 1000)
    return () => window.clearInterval(timer)
  }, [activeAttempt, handleSubmit])

  const handleStart = async (assessment: SkillAssessment) => {
    setError(null)
    setLastResult(null)
    try {
      const started = await assessmentService.startAttempt(assessment.id)
      setActiveAttempt(started.attempt)
      setQuestions(started.questions)
      setAnswers({})
      setSecondsLeft(assessment.duration_minutes * 60)
    } catch {
      setError('Unable to start assessment. Ensure your account is linked to an employee record.')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Skill Assessments</h1>
          <p className="text-sm text-muted-foreground">
            Timed technical evaluations to verify competencies and update proficiency levels
          </p>
        </div>
        {activeAttempt && (
          <Badge variant="destructive" className="gap-1.5 px-3 py-1 text-sm">
            <Clock className="h-4 w-4" />
            <span data-testid="assessment-timer">{formatRemaining(secondsLeft)}</span>
          </Badge>
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">
          {error}
        </div>
      )}

      {lastResult && (
        <Card>
          <CardHeader>
            <CardTitle>Assessment Result: {lastResult.assessment_title}</CardTitle>
          </CardHeader>
          <CardContent className="flex items-center gap-4 text-sm">
            <span className="text-xl font-bold">{lastResult.score_percentage}%</span>
            <Badge variant={lastResult.passed ? 'default' : 'destructive'}>
              {lastResult.passed ? 'Passed · Skill Verified' : 'Needs Review'}
            </Badge>
          </CardContent>
        </Card>
      )}

      {activeAttempt ? (
        <Card>
          <CardHeader>
            <CardTitle>{activeAttempt.assessment_title}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-5">
            {questions.map((q, idx) => (
              <fieldset key={q.id} className="space-y-2 rounded-md border p-4">
                <legend className="px-1 text-sm font-semibold">
                  {idx + 1}. {q.prompt}
                </legend>
                <div className="space-y-1.5">
                  {q.options.map((opt, optIdx) => (
                    <label key={optIdx} className="flex items-center gap-2 text-sm cursor-pointer">
                      <input
                        type="radio"
                        name={`q-${q.id}`}
                        checked={answers[q.id] === optIdx}
                        onChange={() => setAnswers((prev) => ({ ...prev, [q.id]: optIdx }))}
                      />
                      <span>{opt}</span>
                    </label>
                  ))}
                </div>
              </fieldset>
            ))}
            <Button type="button" onClick={handleSubmit}>
              Submit Assessment
            </Button>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {assessments.map((item) => (
            <Card key={item.id}>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle>{item.title}</CardTitle>
                <Badge variant="secondary">{item.skill_name}</Badge>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <p className="text-muted-foreground">{item.description || 'Timed skill check.'}</p>
                <div className="flex items-center justify-between text-xs text-muted-foreground">
                  <span>Duration: {item.duration_minutes} mins</span>
                  <span>Pass threshold: {item.passing_score_percentage}%</span>
                  <span>{item.question_count} questions</span>
                </div>
                <Button onClick={() => handleStart(item)}>Start Assessment</Button>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
