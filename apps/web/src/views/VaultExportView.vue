<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { Archive, CheckCircle2, ChevronRight, Download, FileCode2, FileJson2, FileText, FolderOpen, HardDrive, LoaderCircle, ShieldCheck } from 'lucide-vue-next'
import { downloadVault, vaultApi, type VaultJob, type VaultOptions } from '../api/workspaces'
import { friendlyError } from '../utils/friendly'
import WorkbenchShell from '../components/WorkbenchShell.vue'

const options = ref<VaultOptions>({ include_evidence: true, include_profile: true, include_reviews: true, include_actions: true, include_views: true, include_json_projection: true })
const labels: Record<keyof VaultOptions, string> = { include_evidence: '证据碎片', include_profile: '成长画像', include_reviews: '复盘报告', include_actions: '行动项', include_views: '离线图谱与变化视图', include_json_projection: '画像 JSON 投影' }
const job = ref<VaultJob | null>(null)
const files = ref<Array<{ path: string; bytes: number }>>([])
const preview = ref('')
const error = ref('')
const busy = ref(false)
let timer: ReturnType<typeof setInterval> | undefined
const running = computed(() => !!job.value && ['queued', 'running'].includes(job.value.status))
const groups = computed(() => {
  const map = new Map<string, typeof files.value>()
  files.value.forEach((file) => { const key = file.path.includes('/') ? file.path.split('/')[0] : '根目录'; map.set(key, [...(map.get(key) || []), file]) })
  return [...map.entries()]
})

async function loadFiles(id: number): Promise<void> {
  try { files.value = (await vaultApi.files(id)).files } catch (err) { error.value = friendlyError(err) }
}
async function poll(): Promise<void> {
  if (!job.value) return
  if (!running.value) { clearInterval(timer); if (job.value.status === 'succeeded') await loadFiles(job.value.id); return }
  try { job.value = await vaultApi.status(job.value.id) } catch (err) { clearInterval(timer); error.value = friendlyError(err) }
}
async function build(): Promise<void> {
  busy.value = true
  error.value = ''
  preview.value = ''
  files.value = []
  try { job.value = await vaultApi.build(options.value); timer = setInterval(poll, 1000) } catch (err) { error.value = friendlyError(err) } finally { busy.value = false }
}
async function showFile(path: string): Promise<void> {
  if (!job.value) return
  try { preview.value = (await vaultApi.preview(job.value.id, path)).preview } catch (err) { error.value = friendlyError(err) }
}
function formatBytes(bytes: number): string { return bytes < 1024 ? `${bytes} B` : bytes < 1024 * 1024 ? `${(bytes / 1024).toFixed(1)} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB` }
onMounted(() => { if (job.value?.status === 'succeeded') loadFiles(job.value.id) })
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <WorkbenchShell eyebrow="OPEN FORMAT EXPORT" title="Vault 导出中心" description="把画像、证据与复盘变成真正属于你的文件。PostgreSQL 保存事实，Vault 让你随时带走。">
    <p v-if="error" class="mb-5 rounded-xl border border-[#FF6B6B]/25 bg-[#FF6B6B]/8 px-4 py-3 text-sm text-[#FFAAAA]">{{ error }}</p>
    <div class="mb-6 grid gap-4 md:grid-cols-3">
      <div class="workbench-panel flex items-center gap-4 rounded-2xl p-5"><span class="flex h-11 w-11 items-center justify-center rounded-xl bg-[#3DD6C3]/10 text-[#3DD6C3]"><HardDrive :size="20" /></span><div><p class="text-xs text-[#9BACC7]">事实源</p><p class="mt-1 text-sm font-semibold">PostgreSQL</p></div></div>
      <div class="flex items-center justify-center text-[#3DD6C3]"><ChevronRight :size="20" /></div>
      <div class="workbench-panel flex items-center gap-4 rounded-2xl p-5"><span class="flex h-11 w-11 items-center justify-center rounded-xl bg-[#6C7CFF]/12 text-[#9BA8FF]"><Archive :size="20" /></span><div><p class="text-xs text-[#9BACC7]">可携带投影</p><p class="mt-1 text-sm font-semibold">Markdown + JSON + ZIP</p></div></div>
    </div>

    <div class="grid gap-5 lg:grid-cols-[1fr_340px]">
      <section class="workbench-panel min-h-[440px] overflow-hidden rounded-2xl">
        <header class="flex items-center justify-between border-b border-white/8 px-5 py-4"><div><h2 class="text-[17px] font-semibold">文件预览</h2><p class="mt-1 text-[11px] text-[#7386A3]">导出生成后，可逐个查看内容</p></div><span class="rounded-full bg-white/5 px-3 py-1 text-[11px] text-[#9BACC7]">{{ files.length }} 个文件</span></header>
        <div v-if="!files.length" class="flex min-h-[360px] flex-col items-center justify-center px-6 text-center"><span class="flex h-16 w-16 items-center justify-center rounded-2xl border border-[#3DD6C3]/15 bg-[#3DD6C3]/5 text-[#3DD6C3]"><FolderOpen :size="28" /></span><h3 class="mt-4 text-base font-semibold">你的 Vault 正在等待生成</h3><p class="mt-2 max-w-sm text-xs leading-6 text-[#7386A3]">选择右侧导出范围并开始生成。所有文件都可直接用 Obsidian 或任意 Markdown 编辑器打开。</p></div>
        <div v-else class="grid md:grid-cols-[220px_1fr]">
          <div class="border-b border-white/8 p-3 md:border-b-0 md:border-r">
            <div v-for="[group, items] in groups" :key="group" class="mb-3"><p class="px-2 py-1.5 text-[10px] font-semibold tracking-wider text-[#7386A3]">{{ group }}</p><button v-for="file in items" :key="file.path" class="flex w-full items-center gap-2 rounded-lg px-2 py-2 text-left text-[11px] text-[#9BACC7] transition-colors hover:bg-white/5 hover:text-white" @click="showFile(file.path)"><FileCode2 v-if="file.path.endsWith('.html')" :size="13" class="shrink-0 text-[#F2B866]" /><FileJson2 v-else-if="file.path.endsWith('.json')" :size="13" class="shrink-0 text-[#9BA8FF]" /><FileText v-else :size="13" class="shrink-0 text-[#3DD6C3]" /><span class="truncate">{{ file.path }}</span></button></div>
          </div>
          <pre class="max-h-[460px] overflow-auto whitespace-pre-wrap break-words bg-black/15 p-5 font-mono text-[11px] leading-6 text-[#B7C6DB]">{{ preview || '从左侧选择一个文件查看内容。' }}</pre>
        </div>
      </section>

      <aside class="space-y-4">
        <section class="workbench-panel rounded-2xl p-5"><h2 class="text-[17px] font-semibold">导出范围</h2><label v-for="(label, key) in labels" :key="key" class="mt-4 flex cursor-pointer items-center justify-between gap-3 text-sm text-[#C7D5E7]"><span>{{ label }}</span><input v-model="options[key]" type="checkbox" class="h-4 w-4 accent-[#3DD6C3]" /></label><button class="workbench-primary mt-6 flex w-full items-center justify-center gap-2 rounded-xl px-4 py-3 text-sm font-semibold" :disabled="busy || running" @click="build"><LoaderCircle v-if="running" :size="16" class="animate-spin" /><Archive v-else :size="16" />{{ running ? '正在生成…' : '生成 Vault' }}</button></section>
        <section v-if="job" class="workbench-panel rounded-2xl p-5"><p class="text-[11px] tracking-wider text-[#7386A3]">EXPORT JOB #{{ job.id }}</p><p class="mt-2 flex items-center gap-2 text-sm" :class="job.status === 'succeeded' ? 'text-[#3DD6C3]' : 'text-[#F2B866]'"><CheckCircle2 v-if="job.status === 'succeeded'" :size="16" />{{ job.status === 'succeeded' ? '导出完成' : job.status === 'failed' ? '生成失败' : '正在处理' }}</p><div class="mt-3 flex justify-between text-xs text-[#9BACC7]"><span>{{ job.file_count }} 个文件</span><span>{{ formatBytes(job.file_size) }}</span></div><button v-if="job.status === 'succeeded'" class="mt-4 flex w-full items-center justify-center gap-2 rounded-xl border border-[#3DD6C3]/30 bg-[#3DD6C3]/8 px-4 py-2.5 text-sm font-semibold text-[#3DD6C3] hover:bg-[#3DD6C3]/15" @click="downloadVault(job.id)"><Download :size="15" />下载 ZIP</button><p class="mt-2 text-center text-[10px] text-[#7386A3]">下载文件保留 24 小时，请及时保存</p></section>
        <section class="rounded-2xl border border-[#F2B866]/15 bg-[#F2B866]/5 p-5"><h3 class="flex items-center gap-2 text-sm font-semibold text-[#F2B866]"><ShieldCheck :size="15" />请妥善保管导出</h3><p class="mt-2 text-xs leading-6 text-[#9BACC7]">Vault 可能包含个人敏感信息。分享前请检查内容，Cairn 不会自动上传导出文件。</p></section>
      </aside>
    </div>
  </WorkbenchShell>
</template>
