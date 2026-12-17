import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from '@/components/layout/AppShell'
import { ProtectedRoute } from '@/components/layout/ProtectedRoute'
import { OrgAdminDashboard } from '@/dashboards/OrgAdminDashboard'
import { SuperAdminDashboard } from '@/dashboards/SuperAdminDashboard'
import { EmployeeDashboard } from '@/dashboards/EmployeeDashboard'
import { DashboardRouterPage } from '@/pages/DashboardRouterPage'
import { EmployeeDirectoryPage } from '@/pages/EmployeeDirectoryPage'
import { DepartmentsPage } from '@/pages/DepartmentsPage'
import { TeamsPage } from '@/pages/TeamsPage'
import { OrgChartPage } from '@/pages/OrgChartPage'
import { SkillLibraryPage } from '@/pages/SkillLibraryPage'
import { SkillMatrixPage } from '@/pages/SkillMatrixPage'
import { AssessmentsPage } from '@/pages/AssessmentsPage'
import { SkillGapPage } from '@/pages/SkillGapPage'
import { ProjectsPage } from '@/pages/ProjectsPage'
import { TrainingPage } from '@/pages/TrainingPage'
import { CertificationsPage } from '@/pages/CertificationsPage'
import { PerformancePage } from '@/pages/PerformancePage'
import { CareerRoadmapPage } from '@/pages/CareerRoadmapPage'
import { InternalJobsPage } from '@/pages/InternalJobsPage'
import { AssistantPage } from '@/pages/AssistantPage'
import { NotificationsPage } from '@/pages/NotificationsPage'
import { AnalyticsPage } from '@/pages/AnalyticsPage'
import { ForgotPasswordPage } from '@/pages/ForgotPasswordPage'
import { LoginPage } from '@/pages/LoginPage'
import { RegisterOrgPage } from '@/pages/RegisterOrgPage'

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterOrgPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <AppShell>
                <DashboardRouterPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/organization"
          element={
            <ProtectedRoute allowedRoles={['org_admin', 'super_admin']}>
              <AppShell>
                <OrgAdminDashboard />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/platform-admin"
          element={
            <ProtectedRoute allowedRoles={['super_admin']}>
              <AppShell>
                <SuperAdminDashboard />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/employees"
          element={
            <ProtectedRoute allowedRoles={['super_admin', 'org_admin', 'hr_manager', 'project_manager']}>
              <AppShell>
                <EmployeeDirectoryPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/departments"
          element={
            <ProtectedRoute allowedRoles={['super_admin', 'org_admin', 'hr_manager']}>
              <AppShell>
                <DepartmentsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/teams"
          element={
            <ProtectedRoute
              allowedRoles={['super_admin', 'org_admin', 'hr_manager', 'project_manager']}
            >
              <AppShell>
                <TeamsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/org-chart"
          element={
            <ProtectedRoute>
              <AppShell>
                <OrgChartPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/skills"
          element={
            <ProtectedRoute>
              <AppShell>
                <SkillLibraryPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/skill-matrix"
          element={
            <ProtectedRoute>
              <AppShell>
                <SkillMatrixPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/assessments"
          element={
            <ProtectedRoute>
              <AppShell>
                <AssessmentsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/skill-gaps"
          element={
            <ProtectedRoute
              allowedRoles={[
                'super_admin',
                'org_admin',
                'hr_manager',
                'project_manager',
                'training_coordinator',
              ]}
            >
              <AppShell>
                <SkillGapPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/projects"
          element={
            <ProtectedRoute>
              <AppShell>
                <ProjectsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/training"
          element={
            <ProtectedRoute>
              <AppShell>
                <TrainingPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/certifications"
          element={
            <ProtectedRoute>
              <AppShell>
                <CertificationsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/performance"
          element={
            <ProtectedRoute>
              <AppShell>
                <PerformancePage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/careers"
          element={
            <ProtectedRoute>
              <AppShell>
                <CareerRoadmapPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/jobs"
          element={
            <ProtectedRoute>
              <AppShell>
                <InternalJobsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/assistant"
          element={
            <ProtectedRoute>
              <AppShell>
                <AssistantPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/notifications"
          element={
            <ProtectedRoute>
              <AppShell>
                <NotificationsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/analytics"
          element={
            <ProtectedRoute
              allowedRoles={[
                'super_admin',
                'org_admin',
                'hr_manager',
                'project_manager',
                'training_coordinator',
              ]}
            >
              <AppShell>
                <AnalyticsPage />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <AppShell>
                <EmployeeDashboard />
              </AppShell>
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
