import { reactive, computed } from 'vue'
import { authApi, api } from '../api/client'
import type {
  ChangePasswordPayload,
  TokenResponse,
  UpdateProfilePayload,
  UserProfile,
} from '../types'

const defaultProfile: UserProfile = {
  id: 0,
  email: '',
  nickname: '',
  bio: '',
  avatar_preset: 'spark',
  avatar_color: '#4F46E5',
}

function storedProfile(): UserProfile {
  return {
    ...defaultProfile,
    email: localStorage.getItem('cairn_email') || '',
    nickname: localStorage.getItem('cairn_nickname') || '',
    bio: localStorage.getItem('cairn_bio') || '',
    avatar_preset: localStorage.getItem('cairn_avatar_preset') || 'spark',
    avatar_color: localStorage.getItem('cairn_avatar_color') || '#4F46E5',
  }
}

const state = reactive({
  token: localStorage.getItem('cairn_token') || '',
  email: localStorage.getItem('cairn_email') || '',
  profile: storedProfile(),
})

function persist(email: string, tokens: TokenResponse): void {
  state.token = tokens.access_token
  state.email = email
  localStorage.setItem('cairn_token', tokens.access_token)
  localStorage.setItem('cairn_email', email)
}

function persistProfile(profile: UserProfile): void {
  state.profile = { ...profile }
  localStorage.setItem('cairn_nickname', profile.nickname || '')
  localStorage.setItem('cairn_bio', profile.bio || '')
  localStorage.setItem('cairn_avatar_preset', profile.avatar_preset || 'spark')
  localStorage.setItem('cairn_avatar_color', profile.avatar_color || '#4F46E5')
}

export const auth = {
  state,
  isLoggedIn: computed(() => Boolean(state.token)),
  displayName: computed(() => state.profile.nickname || state.email.split('@')[0] || '我'),

  async register(email: string, password: string): Promise<void> {
    await api.post('/auth/register', { email, password })
    const tokens = await api.post<TokenResponse>('/auth/login', { email, password })
    persist(email, tokens)
    auth.loadProfile().catch((error: unknown) => console.error(error))
  },

  async login(email: string, password: string): Promise<void> {
    const tokens = await api.post<TokenResponse>('/auth/login', { email, password })
    persist(email, tokens)
    auth.loadProfile().catch((error: unknown) => console.error(error))
  },

  async loadProfile(): Promise<UserProfile | null> {
    if (!state.token) return null
    const profile = await authApi.me()
    persistProfile(profile)
    return profile
  },

  async updateProfile(payload: UpdateProfilePayload): Promise<UserProfile> {
    const profile = await authApi.updateProfile(payload)
    persistProfile(profile)
    return profile
  },

  async changePassword(payload: ChangePasswordPayload): Promise<void> {
    await authApi.changePassword(payload)
  },

  logout(): void {
    state.token = ''
    state.email = ''
    state.profile = { ...defaultProfile }
    localStorage.removeItem('cairn_token')
    localStorage.removeItem('cairn_email')
    localStorage.removeItem('cairn_nickname')
    localStorage.removeItem('cairn_bio')
    localStorage.removeItem('cairn_avatar_preset')
    localStorage.removeItem('cairn_avatar_color')
  },
}
