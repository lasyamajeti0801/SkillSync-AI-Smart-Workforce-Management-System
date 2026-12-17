# SkillSync AI – User Manual

## Role Workspaces
1. **Super Administrator**: Platform metrics, tenant activation/suspension, system health latency, security events (`GET /platform-overview/`, `/system-health/`).
2. **Organization Administrator**: Company profile, branches, departments, retention rules, permissions catalog (`/organization`).
3. **HR Manager**: Workforce KPIs, employee directory + CSV/Excel bulk import, skill gap heatmaps, certifications verification, PDF/Excel reports (`/dashboard`, `/employees`, `/analytics`, `/certifications`).
4. **Project Manager**: Active projects, skill requirements, AI candidate ranking, OR-Tools optimization, explicit human allocation approvals (`/projects`).
5. **Employee**: Personal profile, PDF/DOCX resume upload & skill verification, timed technical assessments, AI course recommendations, learning paths, internal job applications, performance goals & self-assessments, career roadmaps, AI workforce assistant (`/profile`, `/assessments`, `/training`, `/jobs`, `/careers`, `/performance`, `/assistant`).
6. **Training Coordinator**: Training catalog management, enrollment velocity, completion analytics, training effectiveness scores, scheduled calendar sessions (`/dashboard`, `/training`).

## Key Workflows
- **AI Resume Verification**: Upload `.pdf` or `.docx` in Employee Profile -> inspect extracted skills/education/experience -> verify & apply normalized skills.
- **Human-in-the-Loop Allocations**: AI recommendations and OR-Tools schedules are strictly advisory (`advisory_only=true`). A Project Manager must explicitly click **Approve** or **Reject** before employee availability adjusts.
- **Theme & Accessibility**: Toggle Light/Dark mode in the top navbar (`localStorage` persisted), use `Skip to main content` for keyboard navigation, and press `Escape` to close mobile navigation drawers.
