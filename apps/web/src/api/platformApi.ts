import { api } from './client'
import type { ConsentRecord, PairRelationship } from '../types'

export interface CreatePairPayload {
  counterpart_email: string
  note?: string
}

export interface GrantConsentPayload {
  consent_type: string
  counterpart_id: number
  version?: string
}

export const platformApi = {
  listPairs: () => api.get<PairRelationship[]>('/platform/pairs'),

  createPair: (payload: CreatePairPayload) =>
    api.post<PairRelationship>('/platform/pairs', payload),

  confirmPair: (pairId: number) =>
    api.post<PairRelationship>(`/platform/pairs/${pairId}/confirm`),

  revokePair: (pairId: number) =>
    api.deleteCompat<void>(
      `/platform/pairs/${pairId}/delete`,
      `/platform/pairs/${pairId}`,
    ),

  listConsents: (consentType?: string) =>
    api.get<ConsentRecord[]>(
      `/platform/consents${consentType ? `?consent_type=${encodeURIComponent(consentType)}` : ''}`,
    ),

  grantConsent: (payload: GrantConsentPayload) =>
    api.post<ConsentRecord>('/platform/consents', { version: 'v1', ...payload }),

  revokeConsent: (consentId: number) =>
    api.deleteCompat<void>(
      `/platform/consents/${consentId}/delete`,
      `/platform/consents/${consentId}`,
    ),
}
