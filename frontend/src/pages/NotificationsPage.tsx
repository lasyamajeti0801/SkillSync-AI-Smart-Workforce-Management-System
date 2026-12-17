import { useEffect, useState } from 'react'
import { apiClient } from '@/services/api'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface NotificationItem {
  id: string
  title: string
  message: string
  category: string
  is_read: boolean
  created_at: string
}

interface PreferencesState {
  in_app_enabled: boolean
  email_enabled: boolean
  training_reminders: boolean
  project_alerts: boolean
  certification_expiry_alerts: boolean
}

export function NotificationsPage() {
  const [items, setItems] = useState<NotificationItem[]>([])
  const [prefs, setPrefs] = useState<PreferencesState | null>(null)
  const [loading, setLoading] = useState(true)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([
      apiClient.get<{ results: NotificationItem[] }>('/notifications/'),
      apiClient.get<PreferencesState>('/notifications/preferences/'),
    ])
      .then(([nRes, pRes]) => {
        if (active) {
          setItems(nRes.data.results)
          setPrefs(pRes.data)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tick])

  const handleMarkRead = async (id: string) => {
    await apiClient.post(`/notifications/${id}/mark-read/`)
    setTick((t) => t + 1)
  }

  const handleMarkAllRead = async () => {
    await apiClient.post('/notifications/mark-all-read/')
    setTick((t) => t + 1)
  }

  const togglePref = async (key: keyof PreferencesState) => {
    if (!prefs) return
    const next = { ...prefs, [key]: !prefs[key] }
    const res = await apiClient.put<PreferencesState>('/notifications/preferences/', next)
    setPrefs(res.data)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Notification Center</h1>
          <p className="text-sm text-muted-foreground">
            Real-time alerts for training reminders, project allocations, and certification renewals
          </p>
        </div>
        <Button type="button" variant="outline" onClick={handleMarkAllRead}>
          Mark All Read
        </Button>
      </div>

      {prefs && (
        <Card>
          <CardHeader>
            <CardTitle>Notification Preferences</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-2">
            {(
              [
                ['in_app_enabled', 'In-App'],
                ['email_enabled', 'Email'],
                ['training_reminders', 'Training'],
                ['project_alerts', 'Projects'],
                ['certification_expiry_alerts', 'Cert Expiry'],
              ] as const
            ).map(([key, label]) => (
              <Button
                key={key}
                type="button"
                size="sm"
                variant={prefs[key] ? 'default' : 'outline'}
                onClick={() => togglePref(key)}
              >
                {label}: {prefs[key] ? 'On' : 'Off'}
              </Button>
            ))}
          </CardContent>
        </Card>
      )}

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading notifications...</p>
      ) : items.length === 0 ? (
        <Card>
          <CardContent className="py-6 text-sm text-muted-foreground">
            You are all caught up — no notifications right now.
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-2">
          {items.map((n) => (
            <Card key={n.id}>
              <CardContent className="flex items-center justify-between gap-3 py-4">
                <div>
                  <p className="text-sm font-semibold">{n.title}</p>
                  <p className="text-xs text-muted-foreground">{n.message}</p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant={n.is_read ? 'outline' : 'default'}>
                    {n.is_read ? 'Read' : 'New'}
                  </Badge>
                  {!n.is_read && (
                    <Button size="sm" variant="outline" onClick={() => handleMarkRead(n.id)}>
                      Dismiss
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
