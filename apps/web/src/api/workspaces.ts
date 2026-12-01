import { api } from './client'

export interface LocalSource {
  id: number | null
  source_kind: string
  root_path: string | null
  is_enabled: boolean
  capability_status: string
  note: string
  last_scan_at: string | null
}

export interface ScanJob {
  id: number
  status: string
  counts: Record<string, number>
  error_code?: string | null
}

export interface Candidate {
  id: number
  source_key: string
  title: string
  session_at: string | null
  turn_count: number
  file_size: number
  status: string
  error_code: string | null
}

export interface CandidatePreview {
  preview_id: string
  title: string
  total_turns: number
  anomalies: string[]
  turns: Array<{ turn_id: string; seq: number; user_content: string; assistant_content: string; low_confidence: boolean }>
}

export interface VaultJob {
  id: number
  status: string
  file_count: number
  file_size: number
  error_code: string | null
  expires_at: string | null
}

export interface VaultOptions {
  include_evidence: boolean
  include_profile: boolean
  include_reviews: boolean
  include_actions: boolean
  include_views: boolean
  include_json_projection: boolean
}

export interface NodeEvidence {
  items: Array<{ fragment_id: number; payload: Record<string, unknown>; source_ref: string; created_at: string }>
  judgments: Array<{ id: number; report_id: number; section: string; payload: Record<string, unknown> }>
  next_cursor: number | null
}

export const localApi = {
  sources: () => api.get<LocalSource[]>('/ingestion/local/sources'),
  saveSource: (source_kind: string, root_path: string, is_enabled: boolean) =>
    api.post<{ id: number }>('/ingestion/local/sources', { source_kind, root_path, is_enabled }),
  scan: (source_id: number, mode: string) =>
    api.post<ScanJob>('/ingestion/local/scans', { source_id, mode }),
  scanStatus: (id: number) => api.get<ScanJob>(`/ingestion/local/scans/${id}`),
  retry: (id: number) => api.post<ScanJob>(`/ingestion/local/scans/${id}/retry`),
  candidates: (id: number) => api.get<{ items: Candidate[] }>(`/ingestion/local/scans/${id}/candidates`),
  preview: (id: number) => api.get<CandidatePreview>(`/ingestion/local/candidates/${id}/preview`),
  commit: (scan_job_id: number, candidate_ids: number[]) =>
    api.post<{ items: Array<Record<string, unknown>> }>('/ingestion/local/commits', { scan_job_id, candidate_ids }),
  share: (url: string) => api.post<CandidatePreview>('/ingestion/share-link/preview', { url }),
}

export const vaultApi = {
  build: (options: VaultOptions) => api.post<VaultJob>('/exports/vault/build', options),
  status: (id: number) => api.get<VaultJob>(`/exports/vault/jobs/${id}`),
  files: (id: number) => api.get<{ files: Array<{ path: string; bytes: number }> }>(`/exports/vault/jobs/${id}/files`),
  preview: (id: number, path: string) => api.get<{ preview: string }>(`/exports/vault/jobs/${id}/files?preview_path=${encodeURIComponent(path)}`),
  downloadUrl: (id: number) => `/api/v1/exports/vault/jobs/${id}/download`,
}

export const graphApi = {
  evidence: (key: string, kind: string, limit = 30, cursor?: number) =>
    api.get<NodeEvidence>(`/insights/graph/nodes/${encodeURIComponent(key)}/evidence?kind=${kind}&limit=${limit}${cursor ? `&cursor=${cursor}` : ''}`),
}

export async function downloadVault(id: number): Promise<void> {
  const token = localStorage.getItem('cairn_token')
  const response = await fetch(vaultApi.downloadUrl(id), { headers: token ? { Authorization: `Bearer ${token}` } : {} })
  if (!response.ok) throw new Error('下载失败，请重新生成导出')
  const url = URL.createObjectURL(await response.blob())
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = `cairn-vault-${id}.zip`
  anchor.click()
  URL.revokeObjectURL(url)
}
