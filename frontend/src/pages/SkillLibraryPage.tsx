import { useEffect, useState, type FormEvent } from 'react'
import { useSelector } from 'react-redux'
import type { RootState } from '@/store'
import { skillService } from '@/services/skillService'
import type { ProficiencyTier, SkillRecord, SkillType } from '@/types/skill'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'

export function SkillLibraryPage() {
  const { user } = useSelector((state: RootState) => state.auth)
  const canManage =
    user?.role === 'super_admin' ||
    user?.role === 'org_admin' ||
    user?.role === 'hr_manager' ||
    user?.role === 'training_coordinator'

  const [skills, setSkills] = useState<SkillRecord[]>([])
  const [levels, setLevels] = useState<ProficiencyTier[]>([])
  const [search, setSearch] = useState('')
  const [skillType, setSkillType] = useState<string>('')
  const [newName, setNewName] = useState('')
  const [newType, setNewType] = useState<SkillType>('technical')
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let active = true
    Promise.all([
      skillService.listSkills({
        search: search || undefined,
        skill_type: skillType || undefined,
      }),
      skillService.getProficiencyLevels(),
    ]).then(([skillRes, levelRes]) => {
      if (!active) return
      setSkills(skillRes.results)
      setLevels(levelRes)
    })
    return () => {
      active = false
    }
  }, [search, skillType, tick])

  const handleSeed = async () => {
    await skillService.seedDefaults()
    setTick((t) => t + 1)
  }

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault()
    await skillService.createSkill({ name: newName, skill_type: newType })
    setNewName('')
    setTick((t) => t + 1)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Skill Inventory &amp; Proficiency</h1>
          <p className="text-sm text-muted-foreground">
            Centralized taxonomy of technical, soft, and domain competencies
          </p>
        </div>
        {canManage && (
          <Button variant="outline" onClick={handleSeed}>
            Seed Standard Taxonomy
          </Button>
        )}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>5-Tier Proficiency Rubric</CardTitle>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-3 sm:grid-cols-5">
          {levels.map((lvl) => (
            <div key={lvl.level} className="rounded-md border p-3 text-xs">
              <div className="font-semibold">
                L{lvl.level}: {lvl.label}
              </div>
              <p className="mt-1 text-muted-foreground">{lvl.description}</p>
            </div>
          ))}
        </CardContent>
      </Card>

      {canManage && (
        <Card>
          <CardHeader>
            <CardTitle>Add Skill to Catalog</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="flex flex-wrap gap-3">
              <Input
                placeholder="Skill name (e.g. PyTorch)"
                required
                className="flex-1 min-w-[200px]"
                value={newName}
                onChange={(e) => setNewName(e.target.value)}
              />
              <select
                value={newType}
                onChange={(e) => setNewType(e.target.value as SkillType)}
                className="h-10 rounded-md border border-input bg-background px-3 text-sm"
              >
                <option value="technical">Technical</option>
                <option value="soft">Soft Skill</option>
                <option value="domain">Domain</option>
              </select>
              <Button type="submit">Add Skill</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="flex flex-row flex-wrap items-center gap-3">
          <Input
            placeholder="Search skills..."
            className="flex-1 min-w-[200px]"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            value={skillType}
            onChange={(e) => setSkillType(e.target.value)}
            className="h-10 rounded-md border border-input bg-background px-3 text-sm"
          >
            <option value="">All Types</option>
            <option value="technical">Technical</option>
            <option value="soft">Soft</option>
            <option value="domain">Domain</option>
          </select>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {skills.map((skill) => (
              <div key={skill.id} className="rounded-md border p-3 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold">{skill.name}</span>
                  <Badge variant="secondary">{skill.skill_type}</Badge>
                </div>
                <p className="mt-1 text-xs text-muted-foreground">
                  {skill.category_name || 'Uncategorized'}
                </p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
