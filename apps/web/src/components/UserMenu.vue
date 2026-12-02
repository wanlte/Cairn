<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { BarChart3, ChevronDown, FlaskConical, Info, LockKeyhole, LogOut, Settings2 } from 'lucide-vue-next'
import { auth } from '../stores/auth'
import AvatarBadge from './AvatarBadge.vue'

const emit = defineEmits<{
  settings: []
  intro: []
  logout: []
  metrics: []
  lab: []
  privacy: []
}>()

const open = ref(false)
const root = ref<HTMLElement | null>(null)

function onDocumentClick(event: MouseEvent): void {
  if (!root.value?.contains(event.target as Node)) open.value = false
}

onMounted(() => document.addEventListener('click', onDocumentClick))
onBeforeUnmount(() => document.removeEventListener('click', onDocumentClick))

function run(action: 'settings' | 'intro' | 'logout' | 'metrics' | 'lab' | 'privacy'): void {
  open.value = false
  if (action === 'settings') emit('settings')
  else if (action === 'intro') emit('intro')
  else if (action === 'metrics') emit('metrics')
  else if (action === 'lab') emit('lab')
  else if (action === 'privacy') emit('privacy')
  else emit('logout')
}
</script>

<template>
  <div ref="root" class="relative">
    <button
      type="button"
      class="tactile ui-focus-ring flex items-center gap-2 rounded-full border border-[#e4e8f0] bg-white/80 py-1 pl-1 pr-2.5 text-[12px] font-semibold text-ink transition-colors hover:border-brand/40"
      :aria-expanded="open"
      aria-label="用户菜单"
      @click="open = !open"
    >
      <AvatarBadge
        :preset="auth.state.profile.avatar_preset"
        :color="auth.state.profile.avatar_color"
        :name="auth.displayName.value"
        :size="28"
      />
      <span class="hidden max-w-[110px] truncate sm:inline">{{ auth.displayName.value }}</span>
      <ChevronDown :size="13" :class="open ? 'rotate-180 transition-transform' : 'transition-transform'" />
    </button>

    <div
      v-if="open"
      class="absolute right-0 top-[calc(100%+10px)] z-50 w-[212px] overflow-hidden rounded-[18px] border border-white bg-white/95 p-1.5 shadow-soft backdrop-blur-xl"
    >
      <div class="border-b border-[#eef0f6] px-3 py-2.5">
        <p class="truncate text-[13px] font-semibold text-ink">{{ auth.displayName.value }}</p>
        <p class="truncate text-[11px] text-muted">{{ auth.state.email }}</p>
      </div>
      <button
        type="button"
        class="mt-1 flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-[13px] text-[#434c60] transition-colors hover:bg-brand/8 hover:text-brand"
        @click="run('settings')"
      >
        <Settings2 :size="15" /> 账号设置
      </button>
      <button type="button" class="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-[13px] text-[#434c60] transition-colors hover:bg-brand/8 hover:text-brand" @click="run('privacy')"><LockKeyhole :size="15" /> 隐私与数据流向</button>
      <button type="button" class="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-[13px] text-[#434c60] transition-colors hover:bg-brand/8 hover:text-brand" @click="run('lab')"><FlaskConical :size="15" /> 实验室</button>
      <button
        type="button"
        class="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-[13px] text-[#434c60] transition-colors hover:bg-brand/8 hover:text-brand"
        @click="run('intro')"
      >
        <Info :size="15" /> 产品介绍
      </button>
      <button
        type="button"
        class="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-[13px] text-[#434c60] transition-colors hover:bg-brand/8 hover:text-brand"
        @click="run('metrics')"
      >
        <BarChart3 :size="15" /> 项目评测（高级）
      </button>
      <button
        type="button"
        class="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-left text-[13px] text-[#b42318] transition-colors hover:bg-red-50"
        @click="run('logout')"
      >
        <LogOut :size="15" /> 退出登录
      </button>
    </div>
  </div>
</template>
