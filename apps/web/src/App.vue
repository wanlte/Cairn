<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { BookOpen, ChevronDown, Menu, SlidersHorizontal, Sparkles, X } from 'lucide-vue-next'
import { auth } from './stores/auth'
import { workspace } from './stores/workspace'
import AccountSettingsDialog from './components/AccountSettingsDialog.vue'
import ModelQuickPanel from './components/ModelQuickPanel.vue'
import UserMenu from './components/UserMenu.vue'
import GlobalInteractionLayer from './components/interaction/GlobalInteractionLayer.vue'
import { useViewTransition } from './composables/useViewTransition'

const route = useRoute()
const router = useRouter()
const { navigate } = useViewTransition()
const modelOpen = ref(false)
const settingsOpen = ref(false)
const mobileNav = ref(false)

const onHome = computed(() => route.name === 'plans')
const onData = computed(() => route.name === 'data')
const onKnowledge = computed(() => route.name === 'knowledge')
const onLab = computed(() => route.name === 'lab')
const onReports = computed(() => route.name === 'reports' || route.name === 'report-detail')
const modelSummary = computed(() => {
  const model = workspace.state.model
  const mode = model.credentialMode === '临时使用' ? '临时用一次' : model.credentialMode === '已保存凭证' ? '已保存' : '本机配置'
  return `${model.providerLabel} · ${mode}`
})

function go(name: 'plans' | 'profile' | 'reports' | 'data' | 'knowledge' | 'lab' | 'metrics' | 'intro'): void {
  mobileNav.value = false
  navigate({ name })
}

function logout(): void {
  workspace.reset()
  auth.logout()
  navigate({ name: 'plans' })
}

onMounted(() => {
  if (auth.isLoggedIn.value) auth.loadProfile().catch((error: unknown) => console.error(error))
})
</script>

<template>
  <GlobalInteractionLayer />
  <div v-if="route.name === 'intro'">
    <router-view />
  </div>
  <div v-else-if="route.name === 'login'" class="login-shell">
    <router-view />
  </div>
  <div v-else class="min-h-screen bg-canvas">
    <header class="fixed inset-x-0 top-0 z-40 h-[68px] border-b border-white/70 bg-white/80 backdrop-blur-xl">
      <div class="mx-auto flex h-full max-w-[1440px] items-center justify-between px-5">
        <button type="button" class="vt-brand tactile ui-focus-ring flex items-center gap-2.5" @click="go('plans')">
          <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
            <Sparkles :size="18" />
          </span>
          <span class="text-[17px] font-semibold tracking-tight text-ink">Cairn</span>
        </button>

        <button type="button" class="rounded-lg p-2 text-muted sm:hidden" aria-label="打开导航" @click="mobileNav = !mobileNav"><Menu v-if="!mobileNav" :size="20" /><X v-else :size="20" /></button>

        <nav class="hidden items-center gap-1 rounded-full bg-[#f1f3fa] p-1 sm:flex" :class="mobileNav && '!flex absolute left-4 right-4 top-[62px] z-50 flex-col rounded-2xl bg-white p-2 shadow-soft'">
          <button
            type="button"
            class="tactile ui-focus-ring rounded-full px-5 py-1.5 text-[13px] font-semibold transition-all duration-200"
            :class="onHome ? 'bg-white text-brand shadow-sm' : 'text-[#7a839a] hover:text-ink'"
            @click="go('plans')"
          >
            第二大脑
          </button>
          <button
            type="button"
            class="tactile ui-focus-ring rounded-full px-5 py-1.5 text-[13px] font-semibold transition-all duration-200"
            :class="route.name === 'profile' ? 'bg-white text-brand shadow-sm' : 'text-[#7a839a] hover:text-ink'"
            @click="go('profile')"
          >
            画像
          </button>
          <button
            type="button"
            class="tactile ui-focus-ring rounded-full px-5 py-1.5 text-[13px] font-semibold transition-all duration-200"
            :class="onKnowledge ? 'bg-white text-brand shadow-sm' : 'text-[#7a839a] hover:text-ink'"
            @click="go('knowledge')"
          >
            <BookOpen :size="13" class="mr-1 inline" />知识库
          </button>
          <button
            type="button"
            class="tactile ui-focus-ring rounded-full px-5 py-1.5 text-[13px] font-semibold transition-all duration-200"
            :class="onData ? 'bg-white text-brand shadow-sm' : 'text-[#7a839a] hover:text-ink'"
            @click="go('data')"
          >
            数据
          </button>
          <button
            type="button"
            class="tactile ui-focus-ring rounded-full px-5 py-1.5 text-[13px] font-semibold transition-all duration-200"
            :class="onReports ? 'bg-white text-brand shadow-sm' : 'text-[#7a839a] hover:text-ink'"
            @click="go('reports')"
          >
            报告
          </button>
        </nav>

        <div class="flex items-center gap-2">
          <div class="relative">
            <button
              type="button"
              class="tactile ui-focus-ring hidden items-center gap-1.5 rounded-full border border-[#e4e8f0] bg-white/80 px-3 py-2 text-[12px] font-medium text-[#5b6478] transition-colors hover:border-brand/40 hover:text-brand sm:flex"
              @click="modelOpen = !modelOpen"
            >
              <SlidersHorizontal :size="14" />
              {{ modelSummary }}
              <ChevronDown :size="13" :class="modelOpen ? 'rotate-180 transition-transform' : 'transition-transform'" />
            </button>
            <button
              type="button"
              class="flex h-9 w-9 items-center justify-center rounded-full border border-[#e4e8f0] bg-white text-[#5b6478] sm:hidden"
              aria-label="模型设置"
              @click="modelOpen = !modelOpen"
            >
              <SlidersHorizontal :size="16" />
            </button>
            <ModelQuickPanel :open="modelOpen" @close="modelOpen = false" />
          </div>
          <UserMenu
            @settings="settingsOpen = true"
            @intro="go('intro')"
            @metrics="go('metrics')"
            @lab="go('lab')"
            @privacy="navigate({ name: 'privacy-settings' })"
            @logout="logout"
          />
        </div>
      </div>
    </header>

    <main class="min-h-screen pt-[68px]">
      <router-view />
    </main>
    <AccountSettingsDialog :open="settingsOpen" @close="settingsOpen = false" />
  </div>
</template>
