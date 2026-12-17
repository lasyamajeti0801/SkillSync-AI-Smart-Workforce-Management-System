import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'

function WelcomeWorkspace() {
  return (
    <main className="min-h-screen bg-background p-8 text-foreground">
      <div className="mx-auto max-w-4xl space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-3xl font-bold tracking-tight">SkillSync AI</h1>
          <Badge>Multi-Tenant SaaS</Badge>
        </div>
        <Card>
          <CardHeader>
            <CardTitle>Smart Workforce Management System</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">
              Enterprise platform for skill intelligence, AI resume parsing, semantic project
              matching, constraint-based allocation, and workforce forecasting.
            </p>
          </CardContent>
        </Card>
      </div>
    </main>
  )
}

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<WelcomeWorkspace />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
