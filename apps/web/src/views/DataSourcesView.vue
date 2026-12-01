<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { AlertCircle, CheckCircle2, Clock3, FileJson, FolderSearch, Link2, LoaderCircle, Play, RefreshCw, ShieldCheck, Upload, X } from 'lucide-vue-next'
import { localApi, type Candidate, type CandidatePreview, type LocalSource, type ScanJob } from '../api/workspaces'
import { friendlyError } from '../utils/friendly'
import WorkbenchShell from '../components/WorkbenchShell.vue'
import SourceImportPanel from '../components/SourceImportPanel.vue'

const sources = ref<LocalSource[]>([])
const job = ref<ScanJob | null>(null)
const candidates = ref<Candidate[]>([])
const selected = ref<number[]>([])
const preview = ref<CandidatePreview | null>(null)
const configSource = ref<LocalSource | null>(null)
const rootPath = ref('')
const enabled = ref(true)
const mode = ref('incremental')
const shareUrl = ref('')
const showManual = ref(false)
const error = ref('')
const notice = ref('')
const busy = ref(false)
let timer: ReturnType<typeof setInterval> | undefined

const sourceMeta: Record<string, { label: string; detail: string; icon: typeof FileJson }> = {
  dsh: { label: 'DeepSeek Harness', detail: '工作区会话目录', icon: FolderSearch },
  generic_jsonl: { label: '通用 JSONL', detail: '标准化本地会话文件', icon: FileJson },
}

function statusText(status: string): string {
  return ({ queued: '等待开始', running: '正在扫描', succeeded: '扫描完成', partially_succeeded: '部分文件失败', failed: '扫描失败' } as Record<string, string>)[status] || status
}

async function load(): Promise<void> {
  try { sources.value = await localApi.sources() } catch (err) { error.value = friendlyError(err) }
}

async function saveSource(): Promise<void> {
  if (!configSource.value) return
  busy.value = true
  error.value = ''
  try {
    await localApi.saveSource(configSource.value.source_kind, rootPath.value, enabled.value)
    configSource.value = null
    await load()
  } catch (err) { error.value = friendlyError(err) } finally { busy.value = false }
}

function openConfig(source: LocalSource): void {
  configSource.value = source
  rootPath.value = source.root_path || ''
  enabled.value = source.id ? source.is_enabled : true
}

async function scan(source: LocalSource): Promise<void> {
  if (!source.id) return openConfig(source)
  busy.value = true
  error.value = ''
  try {
    job.value = await localApi.scan(source.id, mode.value)
    candidates.value = []
    selected.value = []
    timer = setInterval(poll, 1200)
  } catch (err) { error.value = friendlyError(err) } finally { busy.value = false }
}

async function poll(): Promise<void> {
  if (!job.value || !['queued', 'running'].includes(job.value.status)) {
    clearInterval(timer)
    if (job.value) candidates.value = (await localApi.candidates(job.value.id)).items
    await load()
    return
  }
  try {
    job.value = await localApi.scanStatus(job.value.id)
    if (!['queued', 'running'].includes(job.value.status)) {
      clearInterval(timer)
      candidates.value = (await localApi.candidates(job.value.id)).items
      await load()
    }
  } catch (err) { clearInterval(timer); error.value = friendlyError(err) }
}

async function retry(): Promise<void> {
  if (!job.value) return
  job.value = await localApi.retry(job.value.id)
  timer = setInterval(poll, 1200)
}

async function showPreview(candidate: Candidate): Promise<void> {
  error.value = ''
  try { preview.value = await localApi.preview(candidate.id) } catch (err) { error.value = friendlyError(err) }
}

async function commit(): Promise<void> {
  if (!job.value || !selected.value.length) return
  busy.value = true
  error.value = ''
  try {
    const result = await localApi.commit(job.value.id, selected.value)
    const failed = result.items.filter((item) => item.status === 'failed').length
    notice.value = failed ? `已处理，${failed} 个文件失败，可重试扫描` : `已入库 ${result.items.filter((item) => item.status === 'committed').length} 个会话，重复项已自动跳过`
    candidates.value = (await localApi.candidates(job.value.id)).items
    selected.value = []
  } catch (err) { error.value = friendlyError(err) } finally { busy.value = false }
}

async function sharePreview(): Promise<void> {
  busy.value = true
  error.value = ''
  try { preview.value = await localApi.share(shareUrl.value.trim()) } catch (err) { error.value = friendlyError(err) } finally { busy.value = false }
}

onMounted(load)
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <WorkbenchShell eyebrow="DATA INTAKE" title="接入中心" description="让散落在本地的 AI 对话自动流入 Cairn。先预览、再入库，每一步都在你的掌控之中。">
    <p v-if="error" class="mb-5 flex items-center gap-2 rounded-xl border border-[#FF6B6B]/25 bg-[#FF6B6B]/8 px-4 py-3 text-sm text-[#FFAAAA]"><AlertCircle :size="16" />{{ error }}</p>
    <p v-if="notice" class="mb-5 flex items-center gap-2 rounded-xl border border-[#35C88A]/25 bg-[#35C88A]/8 px-4 py-3 text-sm text-[#8DE9BD]"><CheckCircle2 :size="16" />{{ notice }}</p>

    <div class="grid gap-5 lg:grid-cols-[1fr_300px]">
      <div class="space-y-5">
        <section class="grid gap-4 sm:grid-cols-2">
          <article v-for="source in sources" :key="source.source_kind" class="workbench-panel group rounded-2xl p-5 transition-transform duration-200 hover:-translate-y-0.5">
            <div class="flex items-start justify-between">
              <span class="flex h-11 w-11 items-center justify-center rounded-xl border border-[#3DD6C3]/15 bg-[#3DD6C3]/8 text-[#3DD6C3]"><component :is="sourceMeta[source.source_kind]?.icon || FileJson" :size="20" /></span>
              <span class="rounded-full border border-white/10 bg-white/5 px-2.5 py-1 text-[11px] text-[#9BACC7]">{{ source.capability_status }}</span>
            </div>
            <h2 class="mt-4 text-[17px] font-semibold">{{ sourceMeta[source.source_kind]?.label || source.source_kind }}</h2>
            <p class="mt-1 text-xs text-[#9BACC7]">{{ sourceMeta[source.source_kind]?.detail }}</p>
            <p class="mt-3 truncate font-mono text-[11px] text-[#7386A3]">{{ source.root_path || '尚未配置目录' }}</p>
            <p class="mt-1 flex items-center gap-1.5 text-[11px] text-[#7386A3]"><Clock3 :size="12" />{{ source.last_scan_at ? new Date(source.last_scan_at).toLocaleString() : '还未扫描' }}</p>
            <div class="mt-4 flex gap-2">
              <button class="workbench-primary flex-1 rounded-xl px-3 py-2 text-xs font-semibold disabled:cursor-not-allowed" :disabled="busy || !source.is_enabled" @click="scan(source)"><Play :size="13" class="mr-1 inline" />扫描</button>
              <button class="rounded-xl border border-white/10 px-3 py-2 text-xs text-[#9BACC7] transition-colors hover:border-[#3DD6C3]/40 hover:text-white" @click="openConfig(source)">配置</button>
            </div>
            <p v-if="source.note" class="mt-3 text-[11px] leading-5 text-[#7386A3]">{{ source.note }}</p>
          </article>
        </section>

        <section class="workbench-panel rounded-2xl p-5">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div><h2 class="text-[17px] font-semibold">手动导入与分享链接</h2><p class="mt-1 text-xs text-[#9BACC7]">没有本地文件？粘贴文本或导入官方导出的内容。</p></div>
            <div class="flex rounded-xl border border-white/10 bg-black/10 p-1 text-xs">
              <button class="rounded-lg px-3 py-1.5" :class="showManual ? 'bg-white/8 text-white' : 'text-[#9BACC7]'" @click="showManual = true"><Upload :size="13" class="mr-1 inline" />文本</button>
              <button class="rounded-lg px-3 py-1.5" :class="!showManual ? 'bg-white/8 text-white' : 'text-[#9BACC7]'" @click="showManual = false"><Link2 :size="13" class="mr-1 inline" />链接</button>
            </div>
          </div>
          <SourceImportPanel v-if="showManual" class="mt-4" @imported="notice = '文本已入库'" />
          <div v-else class="mt-4 flex flex-col gap-2 sm:flex-row">
            <input v-model="shareUrl" class="workbench-input min-w-0 flex-1 px-4 py-3 text-sm" placeholder="粘贴公开分享链接，仅抓取免登录正文" />
            <button class="workbench-primary rounded-xl px-5 py-3 text-sm font-semibold" :disabled="busy || !shareUrl.includes('://')" @click="sharePreview">读取预览</button>
          </div>
          <p class="mt-3 flex items-center gap-1.5 text-[11px] text-[#7386A3]"><ShieldCheck :size="12" />不读取登录态；抓取失败时可回到数据页手动粘贴。</p>
        </section>

        <section v-if="job" class="workbench-panel overflow-hidden rounded-2xl">
          <div class="flex flex-wrap items-center justify-between gap-3 border-b border-white/8 p-5">
            <div><h2 class="text-[17px] font-semibold">扫描任务 #{{ job.id }}</h2><p class="mt-1 text-xs text-[#9BACC7]">{{ statusText(job.status) }} · 发现 {{ job.counts.discovered || 0 }} · 未变化 {{ job.counts.unchanged || 0 }} · 失败 {{ job.counts.failed || 0 }}</p></div>
            <button v-if="job.status === 'failed'" class="flex items-center gap-1.5 rounded-lg border border-white/10 px-3 py-2 text-xs text-[#9BACC7]" @click="retry"><RefreshCw :size="13" />重试</button>
            <LoaderCircle v-else-if="job.status === 'running' || job.status === 'queued'" :size="18" class="animate-spin text-[#3DD6C3]" />
          </div>
          <div v-for="candidate in candidates" :key="candidate.id" class="flex flex-wrap items-center gap-3 border-b border-white/5 px-5 py-3 last:border-0">
            <input v-model="selected" type="checkbox" :value="candidate.id" :disabled="candidate.status !== 'parsed'" class="h-4 w-4 accent-[#3DD6C3]" />
            <div class="min-w-0 flex-1"><p class="truncate text-sm">{{ candidate.title }}</p><p class="mt-0.5 truncate font-mono text-[10px] text-[#7386A3]">{{ candidate.source_key }}</p></div>
            <span class="text-[11px] text-[#9BACC7]">{{ candidate.turn_count }} 轮</span>
            <span class="rounded-full bg-white/5 px-2 py-1 text-[10px]" :class="candidate.status === 'failed' ? 'text-[#FFAAAA]' : 'text-[#8DE9BD]'">{{ candidate.status === 'failed' ? candidate.error_code : '可预览' }}</span>
            <button class="rounded-lg border border-white/10 px-2.5 py-1.5 text-[11px] text-[#9BACC7] hover:text-white" @click="showPreview(candidate)">预览</button>
          </div>
          <p v-if="!candidates.length" class="px-5 py-8 text-center text-sm text-[#7386A3]">扫描完成后，候选会话会出现在这里。</p>
        </section>
      </div>

      <aside class="space-y-4">
        <div class="workbench-panel rounded-2xl p-5"><h3 class="text-sm font-semibold">扫描方式</h3><div class="mt-3 flex rounded-xl border border-white/10 p-1 text-xs"><button class="flex-1 rounded-lg px-2 py-2" :class="mode === 'incremental' ? 'bg-[#3DD6C3]/12 text-[#3DD6C3]' : 'text-[#7386A3]'" @click="mode = 'incremental'">增量</button><button class="flex-1 rounded-lg px-2 py-2" :class="mode === 'full' ? 'bg-[#3DD6C3]/12 text-[#3DD6C3]' : 'text-[#7386A3]'" @click="mode = 'full'">全量</button></div><p class="mt-3 text-[11px] leading-5 text-[#7386A3]">增量扫描依据文件内容指纹跳过未变化文件；全量扫描会重新解析，但不会重复入库。</p></div>
        <div class="rounded-2xl border border-[#F2B866]/15 bg-[#F2B866]/5 p-5"><h3 class="flex items-center gap-2 text-sm font-semibold text-[#F2B866]"><ShieldCheck :size="15" />隐私边界</h3><p class="mt-2 text-xs leading-6 text-[#9BACC7]">只读取你配置的目录。会话正文保存在 Cairn 数据库，仅在需要复盘时按脱敏策略发送给模型。</p></div>
        <div v-if="selected.length" class="workbench-panel sticky bottom-5 rounded-2xl p-4"><p class="text-xs text-[#9BACC7]">已选择 {{ selected.length }} 个会话</p><button class="workbench-primary mt-3 w-full rounded-xl px-4 py-2.5 text-sm font-semibold" :disabled="busy" @click="commit">确认入库</button></div>
      </aside>
    </div>

    <div v-if="configSource" class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-5 backdrop-blur-sm" @click.self="configSource = null">
      <section class="workbench-panel w-full max-w-lg rounded-2xl p-6" role="dialog" aria-modal="true" aria-label="配置本地目录">
        <div class="flex items-start justify-between"><div><h2 class="text-lg font-semibold">配置本地目录</h2><p class="mt-1 text-xs text-[#9BACC7]">{{ sourceMeta[configSource.source_kind]?.label }}</p></div><button aria-label="关闭" @click="configSource = null"><X :size="18" /></button></div>
        <label class="mt-5 block text-xs text-[#9BACC7]">目录绝对路径<input v-model="rootPath" class="workbench-input mt-2 w-full px-4 py-3 font-mono text-sm" placeholder="填写 Cairn 服务可读取的本地目录" /></label>
        <label class="mt-4 flex items-center gap-2 text-sm"><input v-model="enabled" type="checkbox" class="h-4 w-4 accent-[#3DD6C3]" />启用此来源</label>
        <p class="mt-4 rounded-xl bg-white/5 p-3 text-[11px] leading-5 text-[#7386A3]">路径必须存在于运行 Cairn 的机器上。Web 界面不能直接访问你的浏览器文件系统，请填写服务端可读路径。</p>
        <button class="workbench-primary mt-5 w-full rounded-xl px-4 py-3 text-sm font-semibold" :disabled="busy || !rootPath" @click="saveSource">保存配置</button>
      </section>
    </div>

    <div v-if="preview" class="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-sm" @click.self="preview = null">
      <section class="h-full w-full max-w-2xl overflow-y-auto border-l border-white/10 bg-[#0B1020] p-6" role="dialog" aria-modal="true" aria-label="对话预览">
        <div class="flex items-start justify-between gap-4"><div><p class="text-[11px] tracking-widest text-[#3DD6C3]">PREVIEW</p><h2 class="mt-1 text-xl font-semibold">{{ preview.title }}</h2><p class="mt-1 text-xs text-[#9BACC7]">{{ preview.total_turns }} 轮 · 低置信度轮次会在下方标记</p></div><button aria-label="关闭预览" @click="preview = null"><X :size="20" /></button></div>
        <p v-for="item in preview.anomalies" :key="item" class="mt-3 rounded-lg bg-[#F2B866]/8 px-3 py-2 text-xs text-[#F2B866]">{{ item }}</p>
        <article v-for="turn in preview.turns" :key="turn.turn_id" class="mt-5 space-y-3">
          <div class="rounded-2xl rounded-tr-sm border border-[#6C7CFF]/20 bg-[#6C7CFF]/8 p-4"><p class="mb-2 text-[11px] font-semibold text-[#A9B2FF]">你 · 第 {{ turn.seq }} 轮</p><p class="whitespace-pre-wrap text-sm leading-6">{{ turn.user_content || '（缺少用户消息）' }}</p></div>
          <div class="rounded-2xl rounded-tl-sm border border-[#3DD6C3]/15 bg-[#3DD6C3]/5 p-4"><p class="mb-2 text-[11px] font-semibold text-[#3DD6C3]">AI</p><p class="whitespace-pre-wrap text-sm leading-6 text-[#C7D5E7]">{{ turn.assistant_content || '（单边消息，待确认）' }}</p></div>
        </article>
      </section>
    </div>
  </WorkbenchShell>
</template>
