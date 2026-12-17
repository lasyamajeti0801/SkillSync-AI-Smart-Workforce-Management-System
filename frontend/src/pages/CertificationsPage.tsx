import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import { apiClient } from '@/services/api'
import type { RootState } from '@/store'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

interface CertificationItem {
  id: string
  employee_name: string
  employee_code: string
  name: string
  issuing_organization: string
  credential_id: string
  expiry_date: string | null
  verification_status: 'pending' | 'verified' | 'rejected' | 'expired'
}

export function CertificationsPage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const canVerify = ['super_admin', 'org_admin', 'hr_manager', 'training_coordinator'].includes(
    user?.role || '',
  )
  const [items, setItems] = useState<CertificationItem[]>([])
  const [name, setName] = useState('')
  const [issuer, setIssuer] = useState('')
  const [credentialId, setCredentialId] = useState('')
  const [expiryDate, setExpiryDate] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(true)
  const [expiringCount, setExpiringCount] = useState(0)
  const [reminderNotice, setReminderNotice] = useState<string | null>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([
      apiClient.get<{ results: CertificationItem[] }>('/certifications/'),
      apiClient.get<{ count: number }>('/certifications/expiring/?days=30'),
    ])
      .then(([listRes, expRes]) => {
        if (active) {
          setItems(listRes.data.results)
          setExpiringCount(expRes.data.count)
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tick])

  const handleDispatchReminders = async () => {
    const res = await apiClient.post<{ reminders_sent: number; expired_marked: number }>(
      '/certifications/send-reminders/',
      { days_ahead: 30 },
    )
    setReminderNotice(
      `Dispatched ${res.data.reminders_sent} renewal reminder(s); marked ${res.data.expired_marked} expired.`,
    )
    setTick((t) => t + 1)
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    const form = new FormData()
    form.append('name', name)
    form.append('issuing_organization', issuer)
    if (credentialId) form.append('credential_id', credentialId)
    if (expiryDate) form.append('expiry_date', expiryDate)
    if (file) form.append('certificate_file', file)
    await apiClient.post('/certifications/', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    setName('')
    setIssuer('')
    setCredentialId('')
    setExpiryDate('')
    setFile(null)
    setTick((t) => t + 1)
  }

  const handleVerify = async (id: string, decision: 'verified' | 'rejected') => {
    await apiClient.post(`/certifications/${id}/verify/`, { decision })
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Certifications &amp; Credentials</h1>
          <p className="text-sm text-muted-foreground">
            Upload industry certifications, verify employee credentials, and track expiry renewals
            ({expiringCount} expiring within 30 days)
          </p>
        </div>
        {canVerify && (
          <Button type="button" variant="outline" onClick={handleDispatchReminders}>
            Send Renewal Reminders
          </Button>
        )}
      </div>
      {reminderNotice && <p className="text-xs font-medium text-primary">{reminderNotice}</p>}

      <Card>
        <CardHeader>
          <CardTitle>Submit Certification</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-3 sm:grid-cols-5">
            <Input
              placeholder="Certification name"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
            <Input
              placeholder="Issuing org (e.g. AWS)"
              required
              value={issuer}
              onChange={(e) => setIssuer(e.target.value)}
            />
            <Input
              placeholder="Credential ID"
              value={credentialId}
              onChange={(e) => setCredentialId(e.target.value)}
            />
            <Input
              type="date"
              aria-label="Expiry date"
              value={expiryDate}
              onChange={(e) => setExpiryDate(e.target.value)}
            />
            <Input
              type="file"
              accept=".pdf,.png,.jpg,.jpeg"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
            <Button type="submit" className="sm:col-span-5 sm:w-fit">
              Upload Credential
            </Button>
          </form>
        </CardContent>
      </Card>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading certifications...</p>
      ) : (
        <div className="space-y-3">
          {items.map((cert) => (
            <Card key={cert.id}>
              <CardContent className="flex flex-col gap-2 py-4 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="font-medium">
                    {cert.name} · {cert.issuing_organization}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {cert.employee_name} ({cert.employee_code}) · Expires:{' '}
                    {cert.expiry_date || 'No expiry'}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge>{cert.verification_status}</Badge>
                  {canVerify && cert.verification_status === 'pending' && (
                    <>
                      <Button size="sm" onClick={() => handleVerify(cert.id, 'verified')}>
                        Verify
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => handleVerify(cert.id, 'rejected')}
                      >
                        Reject
                      </Button>
                    </>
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
