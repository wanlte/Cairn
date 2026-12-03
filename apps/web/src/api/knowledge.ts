import type { KnowledgeCollection } from '../types'
import { api } from './client'

export interface KnowledgeSource {
  id: number
  root_path: string
  is_enabled: boolean
  last_scan_at: string | null
  file_count: number
  chunk_count: number
}

export interface KnowledgeDirectoryEntry {
  name: string
  path: string
}

export interface KnowledgeDirectoryListing {
  current: string
  parent: string | null
  entries: KnowledgeDirectoryEntry[]
  truncated: boolean
}

export interface KnowledgeScan {
  id: number
  status: string
  counts: Record<string, number>
  error_code: string | null
}

export interface KnowledgeFile {
  id: number
  rel_path: string
  file_type: string
  title: string
  status: string
  error_code: string | null
  chunk_count: number
  file_size: number
  created_at: string | null
}

export interface KnowledgeSearchItem {
  chunk_id: number
  file_id: number
  source_id?: number | null
  rel_path: string
  file_type: string
  score: number
  snippet: string
}

export interface KnowledgeSearchResult {
  query: string
  items: KnowledgeSearchItem[]
  used_vector: boolean
  used_bm25: boolean
}

export interface KnowledgeAskResult {
  answer: string
  sources: KnowledgeSearchItem[]
  profile_used: boolean
}

export interface TermCount {
  term: string
  count: number
}

export interface RisingTerm {
  term: string
  recent: number
  previous: number
}

export interface KnowledgeStats {
  window_days: number
  totals: { files: number; chunks: number }
  recent_top_terms: TermCount[]
  recurring_terms: TermCount[]
  rising_terms: RisingTerm[]
}

export interface KnowledgeInsights {
  window_days: number
  stats: KnowledgeStats
  summary: string | null
}

export const knowledgeApi = {
  sources: () => api.get<KnowledgeSource[]>('/knowledge/sources'),

  collections: () => api.get<KnowledgeCollection[]>('/knowledge/collections'),

  createCollection: (payload: { name: string; description?: string; source_ids?: number[]; is_default?: boolean }) =>
    api.post<KnowledgeCollection>('/knowledge/collections', payload),

  updateCollection: (
    id: number,
    payload: Partial<{ name: string; description: string; source_ids: number[]; is_default: boolean }>,
  ) => api.patch<KnowledgeCollection>(`/knowledge/collections/${id}`, payload),

  deleteCollection: (id: number) => api.delete<{ deleted: boolean }>(`/knowledge/collections/${id}`),

  browseDirectories: (path?: string) => {
    const query = path ? `?path=${encodeURIComponent(path)}` : ''
    return api.get<KnowledgeDirectoryListing>(`/knowledge/directories${query}`)
  },

  saveSource: (rootPath: string, isEnabled: boolean) =>
    api.post<{ id: number; root_path: string; is_enabled: boolean }>('/knowledge/sources', {
      root_path: rootPath,
      is_enabled: isEnabled,
    }),

  scan: (sourceId: number, mode: 'incremental' | 'full' = 'incremental') =>
    api.post<KnowledgeScan>('/knowledge/scans', { source_id: sourceId, mode }),

  scanStatus: (jobId: number) => api.get<KnowledgeScan>(`/knowledge/scans/${jobId}`),

  files: (sourceId?: number, status?: string) => {
    const query = new URLSearchParams()
    if (sourceId != null) query.set('source_id', String(sourceId))
    if (status) query.set('status', status)
    return api.get<KnowledgeFile[]>(`/knowledge/files?${query.toString()}`)
  },

  search: (query: string, topK = 10, fileType?: string) =>
    api.post<KnowledgeSearchResult>('/knowledge/search', {
      query,
      top_k: topK,
      ...(fileType ? { file_type: fileType } : {}),
    }),

  ask: (query: string, topK = 8) =>
    api.post<KnowledgeAskResult>('/knowledge/ask', { query, top_k: topK, profile_aware: true }),

  insights: (windowDays = 14, llm = false) =>
    api.get<KnowledgeInsights>(`/knowledge/insights?window_days=${windowDays}&llm=${llm}`),
}
