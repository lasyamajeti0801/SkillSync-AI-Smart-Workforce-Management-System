import { useEffect, useState, type ReactNode } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import {
  Bell,
  Building2,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  ShieldCheck,
  Sun,
  Users,
  X,
} from 'lucide-react'
import type { AppDispatch, RootState } from '@/store'
import { setTheme } from '@/store/appSlice'
import { logoutUser } from '@/store/authSlice'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import type { UserRole } from '@/types/auth'

interface NavItem {
  label: string
  to: string
  roles: UserRole[]
  icon: typeof LayoutDashboard
}

const NAV_ITEMS: NavItem[] = [
  {
    label: 'Overview',
    to: '/dashboard',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: LayoutDashboard,
  },
  {
    label: 'Organization',
    to: '/organization',
    roles: ['super_admin', 'org_admin'],
    icon: Building2,
  },
  {
    label: 'Platform Security',
    to: '/platform-admin',
    roles: ['super_admin'],
    icon: ShieldCheck,
  },
  {
    label: 'Workforce',
    to: '/employees',
    roles: ['super_admin', 'org_admin', 'hr_manager', 'project_manager'],
    icon: Users,
  },
  {
    label: 'Departments',
    to: '/departments',
    roles: ['super_admin', 'org_admin', 'hr_manager'],
    icon: Building2,
  },
  {
    label: 'Teams',
    to: '/teams',
    roles: ['super_admin', 'org_admin', 'hr_manager', 'project_manager'],
    icon: Users,
  },
  {
    label: 'Org Chart',
    to: '/org-chart',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: Building2,
  },
  {
    label: 'Skill Library',
    to: '/skills',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: ShieldCheck,
  },
  {
    label: 'Skill Matrix',
    to: '/skill-matrix',
    roles: ['super_admin', 'org_admin', 'hr_manager', 'project_manager', 'training_coordinator'],
    icon: LayoutDashboard,
  },
  {
    label: 'Skill Gaps',
    to: '/skill-gaps',
    roles: ['super_admin', 'org_admin', 'hr_manager', 'project_manager', 'training_coordinator'],
    icon: LayoutDashboard,
  },
  {
    label: 'Projects',
    to: '/projects',
    roles: ['super_admin', 'org_admin', 'hr_manager', 'project_manager', 'employee'],
    icon: LayoutDashboard,
  },
  {
    label: 'Training & LMS',
    to: '/training',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: LayoutDashboard,
  },
  {
    label: 'Certifications',
    to: '/certifications',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: ShieldCheck,
  },
  {
    label: 'Performance',
    to: '/performance',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
    ],
    icon: LayoutDashboard,
  },
  {
    label: 'Career Paths',
    to: '/careers',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: Users,
  },
  {
    label: 'Internal Jobs',
    to: '/jobs',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
    ],
    icon: Building2,
  },
  {
    label: 'AI Assistant',
    to: '/assistant',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'employee',
      'training_coordinator',
    ],
    icon: ShieldCheck,
  },
  {
    label: 'Reports & Analytics',
    to: '/analytics',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'project_manager',
      'training_coordinator',
    ],
    icon: LayoutDashboard,
  },
  {
    label: 'Assessments',
    to: '/assessments',
    roles: [
      'super_admin',
      'org_admin',
      'hr_manager',
      'employee',
      'training_coordinator',
    ],
    icon: ShieldCheck,
  },
  {
    label: 'My Profile',
    to: '/profile',
    roles: ['employee'],
    icon: Users,
  },
]

export function AppShell({ children }: { children: ReactNode }) {
  const dispatch = useDispatch<AppDispatch>()
  const navigate = useNavigate()
  const location = useLocation()
  const { user } = useSelector((state: RootState) => state.auth)
  const { theme } = useSelector((state: RootState) => state.app)
  const [mobileOpen, setMobileOpen] = useState(false)

  useEffect(() => {
    if (!mobileOpen) return
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMobileOpen(false)
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [mobileOpen])

  const visibleNav = NAV_ITEMS.filter((item) => user && item.roles.includes(user.role))

  const handleThemeToggle = () => {
    const next = theme === 'light' ? 'dark' : 'light'
    dispatch(setTheme(next))
    document.documentElement.classList.toggle('dark', next === 'dark')
  }

  const handleLogout = async () => {
    await dispatch(logoutUser())
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-background text-foreground flex overflow-x-hidden">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-md focus:bg-primary focus:px-4 focus:py-2 focus:text-primary-foreground"
      >
        Skip to main content
      </a>
      {mobileOpen && (
        <div
          aria-hidden="true"
          className="fixed inset-0 z-30 bg-black/40 md:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}
      <aside
        className={`${
          mobileOpen ? 'fixed inset-y-0 left-0 z-40 flex flex-col' : 'hidden'
        } w-64 shrink-0 border-r bg-card md:flex md:flex-col`}
      >
        <div className="flex h-16 shrink-0 items-center justify-between border-b px-6">
          <Link to="/dashboard" className="text-lg font-bold tracking-tight text-primary">
            SkillSync AI
          </Link>
          <button
            type="button"
            className="md:hidden"
            aria-label="Close navigation menu"
            onClick={() => setMobileOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <nav aria-label="Main navigation" className="flex-1 overflow-y-auto space-y-1 p-4">
          {visibleNav.map((item) => {
            const Icon = item.icon
            const active = location.pathname === item.to
            return (
              <Link
                key={item.to}
                to={item.to}
                aria-current={active ? 'page' : undefined}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  active
                    ? 'bg-primary text-primary-foreground'
                    : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground'
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </Link>
            )
          })}
        </nav>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-20 flex h-16 shrink-0 items-center justify-between border-b bg-card px-4 md:px-6">
          <div className="flex min-w-0 items-center gap-3">
            <button
              type="button"
              className="md:hidden"
              aria-label="Open navigation menu"
              aria-expanded={mobileOpen}
              onClick={() => setMobileOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="truncate text-sm font-medium text-muted-foreground">
              {user?.organization_name || 'Platform Governance'}
            </span>
          </div>

          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            <Badge variant="secondary">{user?.role.replace('_', ' ')}</Badge>
            <span className="hidden text-sm font-medium sm:inline">{user?.full_name}</span>
            <Link
              to="/notifications"
              aria-label="Notification center"
              className="rounded-md p-2 text-muted-foreground hover:bg-accent hover:text-accent-foreground"
            >
              <Bell className="h-4 w-4" />
            </Link>
            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label="Toggle theme"
              onClick={handleThemeToggle}
            >
              {theme === 'light' ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
            </Button>
            <Button type="button" variant="outline" size="sm" onClick={handleLogout}>
              <LogOut className="mr-1.5 h-4 w-4" />
              Sign Out
            </Button>
          </div>
        </header>

        <main id="main-content" tabIndex={-1} className="flex-1 p-4 md:p-6 focus:outline-none">
          {children}
        </main>
      </div>
    </div>
  )
}
