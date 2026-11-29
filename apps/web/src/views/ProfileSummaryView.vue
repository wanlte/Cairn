<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Download, LoaderCircle } from 'lucide-vue-next'
import { api } from '../api/client'
import { buildProfileSummaryModel, sampleProfileSummary } from '../profile/profileSummaryModel'
import { renderProfileSummaryHtml } from '../profile/profileSummaryHtml'
import { friendlyError } from '../utils/friendly'
import type { ProfileSnapshot } from '../types'

const route = useRoute()
const router = useRouter()
const snapshot = ref<ProfileSnapshot | null>(null)
const loading = ref(true)
const error = ref('')

const isDemo = computed(() => route.query.demo === '1')
const html = computed(() => {
  if (isDemo.value) return renderProfileSummaryHtml(sampleProfileSummary)
  const empty: ProfileSnapshot = {
    id: 0,
    period: '还没有记录',
    status: '',
    previous_snapshot_id: null,
    prompt_version: '',
    model: null,
    provider: null,
    error_code: null,
    created_at: '',
    claims: [],
  }
  return renderProfileSummaryHtml(buildProfileSummaryModel(snapshot.value || empty))
})

onMounted(async () => {
  if (isDemo.value) {
    loading.value = false
    return
  }
  const period = route.query.period
  try {
    snapshot.value =
      typeof period === 'string' && period
        ? await api.get<ProfileSnapshot>(`/profile/snapshot?period=${encodeURIComponent(period)}`)
        : await api.get<ProfileSnapshot>('/profile/current')
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loading.value = false
  }
})

function download(): void {
  const blob = new Blob([html.value], { type: 'text/html;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = '阶段性画像总结.html'
  link.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="relative min-h-[calc(100vh_-_68px)] bg-canvas px-5 pb-8 pt-6">
    <div class="pointer-events-none absolute -right-20 -top-20 h-72 w-72 rounded-full bg-brand/10 blur-3xl" />

    <div class="relative mx-auto max-w-[1040px]">
      <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <button
            type="button"
            class="flex h-9 w-9 items-center justify-center rounded-full border border-line bg-white/80 text-muted transition-colors hover:border-brand/40 hover:text-brand"
            aria-label="返回画像"
            @click="router.push({ name: 'profile' })"
          >
            <ArrowLeft :size="17" />
          </button>
          <div>
            <h1 class="text-[24px] font-semibold tracking-tight text-ink">画像卡片预览</h1>
            <p class="mt-0.5 text-[12px] text-muted">
              {{ isDemo ? '示例模板，内容与真实画像无关' : '用你已记录的画像生成，下载后可离线打开' }}
            </p>
          </div>
        </div>
        <div class="flex flex-wrap gap-2">
          <button v-if="!isDemo" type="button" class="btn ghost small" @click="router.push({ name: 'profile-summary', query: { demo: '1' } })">
            看看示例
          </button>
          <button type="button" class="btn small" :disabled="loading" @click="download">
            <Download :size="14" class="mr-1 inline" /> 下载 HTML
          </button>
        </div>
      </div>

      <p v-if="error" class="mb-4 rounded-[14px] border border-red-100 bg-red-50 px-4 py-2.5 text-[13px] text-[#b42318]">
        {{ error }}
      </p>

      <div v-if="loading" class="flex h-[60vh] items-center justify-center gap-2 text-[13px] text-muted">
        <LoaderCircle :size="16" class="animate-spin text-brand" /> 正在整理卡片…
      </div>
      <div v-else class="overflow-hidden rounded-[22px] border border-white bg-white shadow-glow">
        <iframe
          :srcdoc="html"
          sandbox="allow-same-origin"
          class="h-[calc(100vh_-_210px)] min-h-[520px] w-full border-0 bg-[#f7f5f2]"
          title="阶段性画像总结"
        />
      </div>
    </div>
  </div>
</template>
