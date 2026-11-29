<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { Check, LockKeyhole, Save, X } from 'lucide-vue-next'
import { auth } from '../stores/auth'
import { friendlyError } from '../utils/friendly'
import AvatarBadge from './AvatarBadge.vue'
import RelationSettings from './RelationSettings.vue'

const props = defineProps<{ open: boolean }>()
const emit = defineEmits<{ close: [] }>()

const presets = [
  { value: 'spark', label: '星芒' },
  { value: 'star', label: '星星' },
  { value: 'heart', label: '心形' },
  { value: 'zap', label: '闪电' },
  { value: 'sun', label: '太阳' },
  { value: 'pulse', label: '脉搏' },
]
const colors = ['#4F46E5', '#14B8A6', '#0F766E', '#B45309', '#B42318', '#6D5DF6']

const profileForm = reactive({
  nickname: '',
  bio: '',
  avatar_preset: 'spark',
  avatar_color: '#4F46E5',
})
const passwordForm = reactive({ old_password: '', new_password: '' })
const saving = ref(false)
const changing = ref(false)
const message = ref('')
const error = ref('')

watch(
  () => props.open,
  (open) => {
    if (!open) return
    const profile = auth.state.profile
    profileForm.nickname = profile.nickname
    profileForm.bio = profile.bio
    profileForm.avatar_preset = profile.avatar_preset
    profileForm.avatar_color = profile.avatar_color
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    message.value = ''
    error.value = ''
  },
)

function saveProfile(): void {
  if (saving.value) return
  saving.value = true
  message.value = ''
  error.value = ''
  auth
    .updateProfile({ ...profileForm })
    .then(() => {
      message.value = '资料已保存'
    })
    .catch((err: unknown) => {
      error.value = friendlyError(err)
      console.error(err)
    })
    .finally(() => {
      saving.value = false
    })
}

function changePassword(): void {
  if (changing.value) return
  changing.value = true
  message.value = ''
  error.value = ''
  auth
    .changePassword({ ...passwordForm })
    .then(() => {
      passwordForm.old_password = ''
      passwordForm.new_password = ''
      message.value = '密码已修改'
    })
    .catch((err: unknown) => {
      error.value = friendlyError(err)
      console.error(err)
    })
    .finally(() => {
      changing.value = false
    })
}
</script>

<template>
  <div v-if="open" class="fixed inset-0 z-[70] flex items-center justify-center bg-[#172033]/40 px-4 py-8 backdrop-blur-sm">
    <div class="max-h-[90vh] w-full max-w-[620px] overflow-y-auto rounded-[24px] border border-white bg-white p-6 shadow-glow">
      <div class="flex items-start justify-between gap-4">
        <div>
          <h2 class="text-[19px] font-semibold text-ink">账号设置</h2>
          <p class="mt-1 text-[12px] text-muted">让 Cairn 记住你的样子，邮箱作为账号标识不可修改。</p>
        </div>
        <button type="button" class="flex h-8 w-8 items-center justify-center rounded-full text-muted hover:bg-canvas" aria-label="关闭" @click="emit('close')">
          <X :size="16" />
        </button>
      </div>

      <p v-if="message" class="mt-4 flex items-center gap-2 rounded-xl bg-[#e7f6f3] px-3 py-2 text-[12px] text-teal"><Check :size="14" /> {{ message }}</p>
      <p v-if="error" class="mt-4 rounded-xl bg-red-50 px-3 py-2 text-[12px] text-[#b42318]">{{ error }}</p>

      <section class="mt-5 rounded-[18px] border border-[#eef0f6] p-4">
        <h3 class="text-[14px] font-semibold text-ink">个人资料</h3>
        <div class="mt-4 flex items-center gap-4">
          <AvatarBadge :preset="profileForm.avatar_preset" :color="profileForm.avatar_color" :name="profileForm.nickname || auth.state.email" :size="56" />
          <div>
            <p class="text-[12px] font-semibold text-ink">{{ profileForm.nickname || auth.state.email.split('@')[0] }}</p>
            <p class="mt-1 text-[11px] text-muted">选一个图形和颜色作为你的头像</p>
          </div>
        </div>
        <div class="mt-4 flex flex-wrap gap-2">
          <button
            v-for="item in presets"
            :key="item.value"
            type="button"
            class="rounded-full border px-3 py-1.5 text-[12px] font-medium transition-all"
            :class="profileForm.avatar_preset === item.value ? 'border-brand bg-brand/10 text-brand' : 'border-line text-muted hover:border-brand/40'"
            @click="profileForm.avatar_preset = item.value"
          >
            {{ item.label }}
          </button>
        </div>
        <div class="mt-3 flex flex-wrap gap-2">
          <button
            v-for="color in colors"
            :key="color"
            type="button"
            class="h-7 w-7 rounded-full border-2 transition-transform hover:scale-110"
            :class="profileForm.avatar_color === color ? 'border-ink' : 'border-white'"
            :style="{ backgroundColor: color }"
            :aria-label="`选择颜色 ${color}`"
            @click="profileForm.avatar_color = color"
          />
        </div>
        <label class="mt-4 block text-[12px] font-semibold text-muted">昵称
          <input v-model="profileForm.nickname" class="field mt-1.5" maxlength="30" />
        </label>
        <label class="mt-3 block text-[12px] font-semibold text-muted">简介
          <textarea v-model="profileForm.bio" class="field mt-1.5 min-h-[72px] resize-none" maxlength="160"></textarea>
        </label>
        <label class="mt-3 block text-[12px] font-semibold text-muted">邮箱（不可修改）
          <input :value="auth.state.email" class="field mt-1.5 bg-canvas text-muted" readonly />
        </label>
        <div class="mt-4 flex justify-end">
          <button type="button" class="btn primary small" :disabled="saving" @click="saveProfile">
            <Save :size="13" class="mr-1 inline" /> {{ saving ? '保存中…' : '保存资料' }}
          </button>
        </div>
      </section>

      <section class="mt-4 rounded-[18px] border border-[#eef0f6] p-4">
        <h3 class="flex items-center gap-2 text-[14px] font-semibold text-ink"><LockKeyhole :size="15" class="text-brand" /> 修改密码</h3>
        <label class="mt-4 block text-[12px] font-semibold text-muted">当前密码
          <input v-model="passwordForm.old_password" class="field mt-1.5" type="password" autocomplete="current-password" />
        </label>
        <label class="mt-3 block text-[12px] font-semibold text-muted">新密码（至少 8 位）
          <input v-model="passwordForm.new_password" class="field mt-1.5" type="password" autocomplete="new-password" minlength="8" maxlength="128" />
        </label>
        <div class="mt-4 flex justify-end">
          <button type="button" class="btn small" :disabled="changing" @click="changePassword">
            {{ changing ? '修改中…' : '修改密码' }}
          </button>
        </div>
      </section>

      <RelationSettings />
    </div>
  </div>
</template>
