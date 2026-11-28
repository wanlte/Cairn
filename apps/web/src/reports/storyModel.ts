import type {
  ActionItemRecord,
  ReviewDistributionEntry,
  ReviewReport,
} from '../types'

export interface StoryAction {
  id: number
  content: string
  verification: string
  status: 'PENDING' | 'VERIFIED' | 'REOPENED'
  note: string | null
}

export interface StoryTopic {
  label: string
  count: number
}

export interface StoryEvent {
  title: string
  thinking: string
  outcome: string
  topics: string[]
}

export interface StoryChange {
  before: string
  after: string
}

export interface StoryReport {
  id: number
  dateLabel: string
  title: string
  summary: string
  topics: StoryTopic[]
  events: StoryEvent[]
  changes: StoryChange[]
  actions: StoryAction[]
}

export interface StoryPayload {
  reports: StoryReport[]
  currentId: number | null
  mode: 'app' | 'export'
  generatedAt: string
}

const LIMITS = {
  topics: 8,
  events: 6,
  changes: 6,
  actions: 8,
} as const

function clean(value: unknown): string {
  return typeof value === 'string' ? value.trim() : ''
}

function short(value: string, max: number): string {
  if (!value) return ''
  return value.length > max ? `${value.slice(0, max)}…` : value
}

function dateLabel(createdAt: string): string {
  const date = new Date(createdAt)
  if (Number.isNaN(date.getTime())) return createdAt.slice(0, 10) || '最近'
  return `${date.getFullYear()} 年 ${date.getMonth() + 1} 月 ${date.getDate()} 日`
}

function distributionRows(entries: ReviewDistributionEntry[] | undefined, key: 'domain' | 'topic'): StoryTopic[] {
  return (entries || [])
    .map((item) => ({ label: clean(item[key]).replace(/[，,]/g, '、'), count: Number(item.count) || 0 }))
    .filter((item) => item.label && item.count > 0)
}

function topicsOf(report: ReviewReport): StoryTopic[] {
  const overview = report.overview || {}
  const merged = new Map<string, number>()
  for (const row of [
    ...distributionRows(overview.domain_distribution, 'domain'),
    ...distributionRows(overview.investment_distribution, 'topic'),
  ]) {
    merged.set(row.label, (merged.get(row.label) || 0) + row.count)
  }
  return [...merged.entries()]
    .map(([label, count]) => ({ label, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, LIMITS.topics)
}

function payloadText(item: { payload?: Record<string, unknown> }, keys: string[]): string {
  return keys.map((key) => clean(item.payload?.[key])).join(' ')
}

function eventsOf(report: ReviewReport, topics: StoryTopic[]): StoryEvent[] {
  const labels = topics.map((topic) => topic.label)
  return report.items
    .filter((item) => item.section === 'key_event')
    .slice(0, LIMITS.events)
    .map((item): StoryEvent => {
      const title = clean(item.payload?.background)
      const thinking = clean(item.payload?.my_judgment)
      const outcome = clean(item.payload?.actual_outcome)
      const searchable = `${title} ${thinking} ${outcome}`
      return {
        title: title || '一次值得回看的决定',
        thinking,
        outcome,
        topics: labels.filter((label) => searchable.includes(label)),
      }
    })
    .filter((item) => Boolean(item.title || item.thinking || item.outcome))
}

function changesOf(report: ReviewReport): StoryChange[] {
  return report.items
    .filter((item) => item.section === 'cognitive_change')
    .slice(0, LIMITS.changes)
    .map((item) => ({
      before: clean(item.payload?.old_belief),
      after: clean(item.payload?.new_belief),
    }))
    .filter((item) => Boolean(item.before || item.after))
}

function actionsOf(report: ReviewReport): StoryAction[] {
  return (report.action_items || [])
    .slice(0, LIMITS.actions)
    .map((item: ActionItemRecord) => ({
      id: item.id,
      content: clean(item.content),
      verification: clean(item.verification),
      status: item.status,
      note: clean(item.verification_note) || null,
    }))
    .filter((item) => Boolean(item.content))
}

function summaryOf(report: ReviewReport, topics: StoryTopic[], changes: StoryChange[], actions: StoryAction[]): string {
  const dialogueCount = Number(report.overview?.dialogue_count) || 0
  const focus = topics[0]?.label
  const parts: string[] = []
  parts.push(dialogueCount > 0 ? `回看了 ${dialogueCount} 段对话` : '整理了一次对话记录')
  if (focus) parts.push(`主要集中在「${focus}」`)
  if (changes.length) parts.push(`记下 ${changes.length} 处想法变化`)
  if (actions[0]?.content) parts.push(`下一步是「${short(actions[0].content, 36)}」`)
  const summary = parts.join('，')
  return summary ? `${summary}。` : '这一次的记录已经整理好了。'
}

export function toStoryReport(report: ReviewReport): StoryReport {
  const topics = topicsOf(report)
  const changes = changesOf(report)
  const actions = actionsOf(report)
  const label = dateLabel(report.created_at)
  return {
    id: report.id,
    dateLabel: label,
    title: `${label} 的成长复盘`,
    summary: summaryOf(report, topics, changes, actions),
    topics,
    events: eventsOf(report, topics),
    changes,
    actions,
  }
}

export function toStoryPayload(
  reports: ReviewReport[],
  currentId: number | null,
  mode: 'app' | 'export',
): StoryPayload {
  const storyReports = reports.map(toStoryReport)
  const resolvedId = currentId ?? storyReports[0]?.id ?? null
  return {
    reports: storyReports,
    currentId: resolvedId,
    mode,
    generatedAt: new Date().toISOString(),
  }
}

export function storyTextOf(item: { payload?: Record<string, unknown> }, keys: string[]): string {
  return payloadText(item, keys)
}
