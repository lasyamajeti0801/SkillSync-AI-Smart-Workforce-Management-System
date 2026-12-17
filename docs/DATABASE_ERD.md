# Database Entity-Relationship Diagram

```mermaid
erDiagram
    Organization ||--o{ Branch : has
    Organization ||--|| OrganizationSettings : configures
    Organization ||--o{ User : employs
    Organization ||--o{ Department : contains
    Department ||--o{ Team : groups
    Organization ||--o{ Employee : tracks
    User ||--o| Employee : links
    Employee ||--|| EmployeeProfile : extends
    Employee ||--o{ EmploymentHistory : logs
    Employee ||--o{ ResumeDocument : uploads
    Organization ||--o{ SkillCategory : categorizes
    SkillCategory ||--o{ Skill : contains
    Employee ||--o{ EmployeeSkill : possesses
    Skill ||--o{ EmployeeSkill : mapped_to
    Organization ||--o{ SkillAssessment : hosts
    SkillAssessment ||--o{ AssessmentQuestion : contains
    SkillAssessment ||--o{ AssessmentAttempt : attempts
    Employee ||--o{ AssessmentAttempt : takes
    Organization ||--o{ Project : manages
    Project ||--o{ ProjectSkillRequirement : requires
    Project ||--o{ ProjectMilestone : schedules
    Project ||--o{ ProjectTask : decomposes
    Project ||--o{ ProjectAssignment : staffs
    Employee ||--o{ ProjectAssignment : allocated_to
    Organization ||--o{ TrainingCourse : offers
    TrainingCourse ||--o{ TrainingEnrollment : enrolls
    Employee ||--o{ TrainingEnrollment : completes
    TrainingEnrollment ||--o| TrainingFeedback : collects
    Employee ||--o{ LearningPath : follows
    Employee ||--o{ Certification : holds
    Employee ||--o{ PerformanceGoal : targets
    Employee ||--o{ PerformanceReview : evaluates
    Organization ||--o{ FeedbackEntry : captures
    Organization ||--o{ FeedbackSurvey : runs
    FeedbackSurvey ||--o{ SurveyResponse : collects
    Organization ||--o{ CareerPath : defines
    Employee ||--o{ CareerRoadmap : plans
    Organization ||--o{ InternalJobPosting : publishes
    InternalJobPosting ||--o{ JobApplication : receives
    Employee ||--o{ JobApplication : submits
    User ||--o{ Notification : receives
    Organization ||--o{ WorkforceForecast : forecasts
    Organization ||--o{ AIModelVersion : tracks
    Organization ||--o{ AuditLog : audits
```
