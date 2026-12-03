<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { BookOpen, LoaderCircle, RefreshCw, Search, Sparkles } from 'lucide-vue-next'
import { knowledgeApi, type KnowledgeFile, type KnowledgeScan, type KnowledgeSource } from '../api/knowledge'
import { friendlyError } from '../utils/friendly'
import KnowledgeCollectionPanel from '../components/knowledge/KnowledgeCollectionPanel.vue'
import KnowledgeSourcePanel from '../components/knowledge/KnowledgeSourcePanel.vue'
import KnowledgeFileList from '../components/knowledge/KnowledgeFileList.vue'
import KnowledgeSearchPanel from '../components/knowledge/KnowledgeSearchPanel.vue'
import KnowledgeInsightsPanel from '../components/knowledge/KnowledgeInsightsPanel.vue'

const sources = ref<KnowledgeSource[]>([])
const selectedSourceId = ref<number | null>(null)
const files = ref<KnowledgeFile[]>([])
const scanJob = ref<KnowledgeScan | null>(null)
const tab = ref<'search' | 'insights'>('search')
const busy = ref(false)
const loadingSources = ref(false)
const loadingFiles = ref(false)
const error = ref('')
let timer: ReturnType<typeof setInterval> | undefined

function statusText(status: string): string {
  return (
    {
      queued: '等待开始',
      running: '正在扫描',
      succeeded: '扫描完成',
      partially_succeeded: '部分文件失败',
      failed: '扫描失败',
    } as Record<string, string>
  )[status] || status
}

async function loadSources(): Promise<void> {
  loadingSources.value = true
  error.value = ''
  try {
    sources.value = await knowledgeApi.sources()
    if (selectedSourceId.value == null && sources.value.length) {
      selectedSourceId.value = sources.value[0].id
    }
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loadingSources.value = false
  }
}

async function loadFiles(): Promise<void> {
  if (selectedSourceId.value == null) {
    files.value = []
    return
  }
  loadingFiles.value = true
  try {
    files.value = await knowledgeApi.files(selectedSourceId.value)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loadingFiles.value = false
  }
}

async function addSource(rootPath: string, isEnabled: boolean): Promise<void> {
  busy.value = true
  error.value = ''
  try {
    await knowledgeApi.saveSource(rootPath, isEnabled)
    await loadSources()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = false
  }
}

async function scan(source: KnowledgeSource): Promise<void> {
  busy.value = true
  error.value = ''
  try {
    scanJob.value = await knowledgeApi.scan(source.id, 'incremental')
    selectedSourceId.value = source.id
    timer = setInterval(poll, 1500)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = false
  }
}

async function poll(): Promise<void> {
  if (!scanJob.value || !['queued', 'running'].includes(scanJob.value.status)) {
    clearInterval(timer)
    if (scanJob.value) {
      await loadSources()
      await loadFiles()
    }
    return
  }
  try {
    scanJob.value = await knowledgeApi.scanStatus(scanJob.value.id)
    if (!['queued', 'running'].includes(scanJob.value.status)) {
      clearInterval(timer)
      await loadSources()
      await loadFiles()
    }
  } catch (err) {
    clearInterval(timer)
    error.value = friendlyError(err)
  }
}

watch(selectedSourceId, loadFiles)
onMounted(loadSources)
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <div class="relative min-h-screen overflow-hidden bg-canvas px-5 pb-12 pt-10">
    <div class="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-brand/10 blur-3xl" />
    <div class="pointer-events-none absolute -left-20 top-40 h-64 w-64 rounded-full bg-brand-teal/10 blur-3xl" />

    <div class="relative mx-auto max-w-[1200px]">
      <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <span class="flex h-11 w-11 items-center justify-center rounded-[14px] bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
            <BookOpen :size="20" />
          </span>
          <div>
            <h1 class="vt-title text-[30px] font-semibold tracking-tight text-ink">知识库</h1>
            <p class="mt-0.5 text-[13px] text-muted">把本地文件变成可检索、可问答、可回顾的私人记忆。</p>
          </div>
        </div>
        <button type="button" class="btn ghost small tactile ui-focus-ring" :disabled="loadingSources" @click="loadSources">
          <LoaderCircle v-if="loadingSources" :size="14" class="animate-spin" />
          <RefreshCw v-else :size="14" />
          刷新
        </button>
      </div>

      <p v-if="error" class="mb-4 rounded-[14px] border border-red-100 bg-red-50 px-4 py-2.5 text-[13px] text-[#b42318]">{{ error }}</p>

      <div v-if="scanJob && ['queued', 'running'].includes(scanJob.status)" class="mb-4 flex items-center gap-3 rounded-[14px] border border-[#dff5f0] bg-[#f4fffc] px-4 py-3">
        <LoaderCircle :size="16" class="animate-spin text-[#0f9f8c]" />
        <p class="text-[13px] text-[#0f766e]">
          扫描任务 #{{ scanJob.id }} · {{ statusText(scanJob.status) }} · 发现 {{ scanJob.counts.discovered || 0 }} · 失败 {{ scanJob.counts.failed || 0 }}
        </p>
      </div>

      <div class="grid gap-5 lg:grid-cols-[340px_1fr]">
        <aside class="space-y-5">
          <KnowledgeCollectionPanel :sources="sources" />
          <KnowledgeSourcePanel :sources="sources" :busy="busy" @add="addSource" @scan="scan" @select="selectedSourceId = $event.id" />
          <KnowledgeFileList :files="files" :loading="loadingFiles" />
        </aside>

        <main class="min-w-0">
          <div class="mb-4 flex w-fit rounded-full border border-[#e4e8f0] bg-white p-1">
            <button
              type="button"
              class="tactile ui-focus-ring flex items-center gap-1.5 rounded-full px-4 py-1.5 text-[13px] font-semibold transition-all"
              :class="tab === 'search' ? 'bg-brand text-white shadow-sm' : 'text-muted hover:text-ink'"
              @click="tab = 'search'"
            >
              <Search :size="14" />检索问答
            </button>
            <button
              type="button"
              class="tactile ui-focus-ring flex items-center gap-1.5 rounded-full px-4 py-1.5 text-[13px] font-semibold transition-all"
              :class="tab === 'insights' ? 'bg-brand text-white shadow-sm' : 'text-muted hover:text-ink'"
              @click="tab = 'insights'"
            >
              <Sparkles :size="14" />个人洞察
            </button>
          </div>

          <KnowledgeSearchPanel v-if="tab === 'search'" />
          <KnowledgeInsightsPanel v-else />
        </main>
      </div>
    </div>
  </div>
</template>
