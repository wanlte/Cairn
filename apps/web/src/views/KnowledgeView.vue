<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { BookOpen, Database, FileText, FolderPlus, LoaderCircle, RefreshCw, Sparkles } from 'lucide-vue-next'
import { knowledgeApi, type KnowledgeFile, type KnowledgeScan, type KnowledgeSource } from '../api/knowledge'
import { friendlyError } from '../utils/friendly'
import KnowledgeCollectionPanel from '../components/knowledge/KnowledgeCollectionPanel.vue'
import KnowledgeFileList from '../components/knowledge/KnowledgeFileList.vue'
import KnowledgeSourcePanel from '../components/knowledge/KnowledgeSourcePanel.vue'

const sources = ref<KnowledgeSource[]>([])
const selectedSourceId = ref<number | null>(null)
const files = ref<KnowledgeFile[]>([])
const scanJob = ref<KnowledgeScan | null>(null)
const busy = ref(false)
const loadingSources = ref(false)
const loadingFiles = ref(false)
const error = ref('')
let timer: ReturnType<typeof setInterval> | undefined

const totalFiles = computed(() => sources.value.reduce((sum, s) => sum + (s.file_count || 0), 0))
const totalChunks = computed(() => sources.value.reduce((sum, s) => sum + (s.chunk_count || 0), 0))
const lastScanLabel = computed(() => {
  const all = sources.value.map((s) => s.last_scan_at).filter(Boolean) as string[]
  if (!all.length) return '还没有扫描过'
  const latest = new Date(Math.max(...all.map((d) => new Date(d).getTime())))
  return latest.toLocaleString()
})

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

async function scanAll(): Promise<void> {
  if (!sources.value.length) return
  const first = sources.value[0]
  await scan(first)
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

function selectSource(source: KnowledgeSource): void {
  selectedSourceId.value = source.id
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
      <!-- 标题区 -->
      <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <span class="flex h-11 w-11 items-center justify-center rounded-[14px] bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
            <BookOpen :size="20" />
          </span>
          <div>
            <h1 class="text-[30px] font-semibold tracking-tight text-ink">知识库</h1>
            <p class="mt-0.5 text-[13px] text-muted">把本地文件变成 AI 可理解的资料。添加来源 → 扫描 → 组合成资料集。</p>
          </div>
        </div>
        <button type="button" class="btn ghost small" :disabled="loadingSources" @click="loadSources">
          <LoaderCircle v-if="loadingSources" :size="14" class="animate-spin" />
          <RefreshCw v-else :size="14" />
          刷新
        </button>
      </div>

      <!-- 错误 -->
      <p v-if="error" class="mb-4 rounded-[14px] border border-red-100 bg-red-50 px-4 py-2.5 text-[13px] text-[#b42318]">{{ error }}</p>

      <!-- 顶部概览卡 -->
      <div class="mb-6 rounded-[20px] border border-[#eef0f6] bg-white/90 p-5 shadow-soft">
        <div class="flex flex-wrap items-center justify-between gap-4">
          <div class="flex flex-wrap items-center gap-6">
            <div class="flex items-center gap-2.5">
              <span class="flex h-9 w-9 items-center justify-center rounded-[10px] bg-[#eef0ff] text-brand">
                <Database :size="17" />
              </span>
              <div>
                <p class="text-[11px] uppercase tracking-[0.1em] text-muted">来源</p>
                <p class="text-[20px] font-semibold text-ink">{{ sources.length }}</p>
              </div>
            </div>
            <div class="h-10 w-px bg-[#eef0f6]" />
            <div>
              <p class="text-[11px] uppercase tracking-[0.1em] text-muted">文件</p>
              <p class="text-[20px] font-semibold text-ink">{{ totalFiles }}</p>
            </div>
            <div class="h-10 w-px bg-[#eef0f6]" />
            <div>
              <p class="text-[11px] uppercase tracking-[0.1em] text-muted">片段</p>
              <p class="text-[20px] font-semibold text-ink">{{ totalChunks }}</p>
            </div>
            <div class="h-10 w-px bg-[#eef0f6]" />
            <div>
              <p class="text-[11px] uppercase tracking-[0.1em] text-muted">最近扫描</p>
              <p class="text-[12px] text-ink">{{ lastScanLabel }}</p>
            </div>
          </div>
          <div class="flex items-center gap-2">
            <button type="button" class="btn ghost small" :disabled="busy || !sources.length" @click="scanAll">
              <LoaderCircle v-if="busy" :size="13" class="animate-spin" />
              <RefreshCw v-else :size="13" />
              扫描所有
            </button>
          </div>
        </div>

        <!-- 扫描状态条 -->
        <div v-if="scanJob && ['queued', 'running'].includes(scanJob.status)" class="mt-4 flex items-center gap-3 rounded-[12px] border border-[#dff5f0] bg-[#f4fffc] px-3 py-2.5">
          <LoaderCircle :size="15" class="animate-spin text-[#0f9f8c]" />
          <p class="text-[12px] text-[#0f766e]">
            扫描任务 #{{ scanJob.id }} · {{ statusText(scanJob.status) }} · 发现 {{ scanJob.counts.discovered || 0 }} · 失败 {{ scanJob.counts.failed || 0 }}
          </p>
        </div>
      </div>

      <!-- 引导提示 -->
      <div class="mb-6 rounded-[16px] border border-[#e4e8f0] bg-gradient-to-r from-[#f8fafc] to-white p-4">
        <div class="flex items-start gap-3">
          <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-[10px] bg-brand/10 text-brand">
            <Sparkles :size="15" />
          </span>
          <div>
            <p class="text-[13px] font-medium text-ink">使用资料</p>
            <p class="mt-0.5 text-[12px] text-muted">
              添加完来源并扫描后，在 <router-link to="/plans" class="text-brand hover:underline font-medium">第二大脑</router-link> 对话界面随时可以检索和引用这些资料，用于复盘和问答。
            </p>
          </div>
        </div>
      </div>

      <!-- Step 1 + Step 2 两栏 -->
      <div class="grid gap-6 lg:grid-cols-2">
        <!-- Step 1 数据来源 -->
        <section class="rounded-[20px] border border-[#eef0f6] bg-white/90 p-5 shadow-soft">
          <div class="mb-4 flex items-center gap-2.5">
            <span class="flex h-7 w-7 items-center justify-center rounded-[8px] bg-brand/10 text-[12px] font-bold text-brand">1</span>
            <h2 class="text-[16px] font-semibold text-ink">数据来源</h2>
            <span class="text-[11px] text-muted">添加本地文件夹，开始扫描</span>
          </div>

          <KnowledgeSourcePanel :sources="sources" :busy="busy" @add="addSource" @scan="scan" @select="selectSource" />

          <!-- 选中来源的文件列表 -->
          <div v-if="selectedSourceId" class="mt-4 border-t border-[#eef0f6] pt-4">
            <div class="mb-3 flex items-center gap-1.5 text-[12px] font-medium text-ink">
              <FileText :size="13" class="text-brand" />
              文件列表
              <span class="text-[11px] text-muted">({{ files.length }})</span>
            </div>
            <div class="max-h-[320px] overflow-y-auto">
              <KnowledgeFileList :files="files" :loading="loadingFiles" />
            </div>
          </div>
        </section>

        <!-- Step 2 命名知识库 -->
        <section class="rounded-[20px] border border-[#eef0f6] bg-white/90 p-5 shadow-soft">
          <div class="mb-4 flex items-center gap-2.5">
            <span class="flex h-7 w-7 items-center justify-center rounded-[8px] bg-brand/10 text-[12px] font-bold text-brand">2</span>
            <h2 class="text-[16px] font-semibold text-ink">命名知识库</h2>
            <span class="text-[11px] text-muted">把来源组合成可引用的资料集</span>
          </div>

          <KnowledgeCollectionPanel :sources="sources" />
        </section>
      </div>
    </div>
  </div>
</template>
