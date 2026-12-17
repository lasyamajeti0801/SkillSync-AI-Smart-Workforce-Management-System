import { useEffect, useState, type FormEvent } from 'react'
import { apiClient } from '@/services/api'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

interface SourceRef {
  source_type: string
  title: string
  relevance: number
}

interface ChatEntry {
  id: string
  query: string
  response: string
  sources: SourceRef[]
}

export function AssistantPage() {
  const [history, setHistory] = useState<ChatEntry[]>([])
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)

  useEffect(() => {
    let active = true
    apiClient
      .get<{ history: ChatEntry[] }>('/analytics/assistant/')
      .then((res) => {
        if (active) setHistory(res.data.history)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [])

  const handleAsk = async (e: FormEvent) => {
    e.preventDefault()
    if (!query.trim()) return
    setSending(true)
    try {
      const res = await apiClient.post<{
        id: string
        query: string
        answer: string
        sources: SourceRef[]
      }>('/analytics/assistant/', { query })
      setHistory((prev) => [
        {
          id: res.data.id,
          query: res.data.query,
          response: res.data.answer,
          sources: res.data.sources,
        },
        ...prev,
      ])
      setQuery('')
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">AI Workforce Assistant</h1>
        <p className="text-sm text-muted-foreground">
          Permission-aware assistant for skill queries, training guidance, and organization policies
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Ask SkillSync Assistant</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleAsk} className="flex gap-2">
            <Input
              placeholder="Ask about your skills, recommended courses, or remote work policy..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
            <Button type="submit" disabled={sending}>
              {sending ? 'Thinking...' : 'Ask'}
            </Button>
          </form>
        </CardContent>
      </Card>

      {loading ? (
        <p className="text-sm text-muted-foreground">Loading conversation history...</p>
      ) : (
        <div className="space-y-3">
          {history.map((item) => (
            <Card key={item.id}>
              <CardContent className="space-y-2 py-4">
                <p className="text-sm font-semibold">Q: {item.query}</p>
                <p className="text-sm text-muted-foreground">{item.response}</p>
                {item.sources.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {item.sources.map((src, idx) => (
                      <Badge key={`${item.id}-${idx}`} variant="outline">
                        {src.source_type}: {src.title}
                      </Badge>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
