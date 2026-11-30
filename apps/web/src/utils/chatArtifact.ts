export interface HtmlArtifactResult {
  cleanText: string
  html?: string
}

const AI_OPENING_PATTERNS: RegExp[] = [
  /^先说明一下/,
  /^需要说明的是/,
  /^需要注意的是/,
  /^作为一份/,
  /^以下(是|为)/,
  /^下面(是|我)/,
  /^好[，,]|^好的[，,]/,
  /^这份(报告|卡片|总结)/,
  /^我帮你/,
]

const HTML_DOCUMENT_START = /^<!doctype\s+html[\s>]/i
const HTML_TAG_START = /^<html[\s>]/i
const FENCED_JSON = /^```(?:json)?\s*\n?([\s\S]*?)\n?```$/i
const REPLY_KEYS = ['reply', 'content', 'text', 'answer'] as const

function isHtmlDocument(value: string): boolean {
  return HTML_DOCUMENT_START.test(value) || HTML_TAG_START.test(value)
}

export function unwrapChatReply(text: string): string {
  if (!text) return text
  const trimmed = text.trim()
  const fenced = trimmed.match(FENCED_JSON)
  const candidate = (fenced ? fenced[1] : trimmed).trim()
  if (!candidate.startsWith('{') || !candidate.endsWith('}')) return text
  try {
    const parsed = JSON.parse(candidate) as Record<string, unknown>
    for (const key of REPLY_KEYS) {
      const value = parsed[key]
      if (typeof value === 'string' && value.trim()) return value.trim()
    }
  } catch {
    return text
  }
  return text
}

export function extractHtmlArtifact(text: string): HtmlArtifactResult {
  if (!text) return { cleanText: text }

  const fenced = /```html\s*\n?([\s\S]*?)```/gi
  let match: RegExpExecArray | null
  while ((match = fenced.exec(text)) !== null) {
    const candidate = match[1].trim()
    if (isHtmlDocument(candidate)) {
      return { cleanText: text.replace(match[0], '').trim(), html: candidate }
    }
  }

  const trimmed = text.trim()
  if (isHtmlDocument(trimmed)) {
    const close = trimmed.toLowerCase().lastIndexOf('</html>')
    if (close >= 0) {
      const end = close + '</html>'.length
      return { cleanText: trimmed.slice(end).trim(), html: trimmed.slice(0, end) }
    }
    return { cleanText: '', html: trimmed }
  }

  return { cleanText: text }
}

function stripMarkdown(raw: string): string {
  const value = raw
    .trim()
    .replace(/^(#{1,6}\s*|>\s*|[-*+]\s+|\d+\.\s+)/, '')
  return value
    .replace(/\*\*/g, '')
    .replace(/`+/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/^\s*[-—·]\s*/, '')
    .trim()
}

export function cleanChatText(text: string): string {
  if (!text) return ''
  const lines: string[] = []
  for (const raw of text.split('\n')) {
    const value = stripMarkdown(raw)
    if (!value) continue
    if (!lines.length && AI_OPENING_PATTERNS.some((pattern) => pattern.test(value))) continue
    lines.push(value)
  }
  return lines.join('\n')
}

export function humanizeDigest(text: string): string {
  if (!text) return ''

  const lines = text
    .split('\n')
    .map(stripMarkdown)
    .filter((value) => value && !AI_OPENING_PATTERNS.some((pattern) => pattern.test(value)))
  if (!lines.length) return ''
  const joined = lines.join(' ')
  const sentences = joined.match(/[^。！？!?；;]+[。！？!?；;]?/g) || []
  return sentences.slice(0, 4).map((item) => item.trim()).filter(Boolean).join('')
}
