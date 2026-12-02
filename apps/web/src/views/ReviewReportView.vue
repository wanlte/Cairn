<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, ArrowRight, BarChart3, BookOpen, Download, FileText, LoaderCircle, Trash2 } from 'lucide-vue-next'
import { reviewApi } from '../api/client'
import { useViewTransition } from '../composables/useViewTransition'
import { renderInteractiveReportHtml } from '../reports/interactiveReportHtml'
import { toStoryPayload } from '../reports/storyModel'
import { workspace } from '../stores/workspace'
import DeleteConfirmDialog from '../components/DeleteConfirmDialog.vue'
import InteractiveReportView from '../components/InteractiveReportView.vue'
import type { ReviewItem, ReviewReport } from '../types'
import { friendlyDate, friendlyError, friendlyReportStatus } from '../utils/friendly'
import { comparisonText, sectionItems, trendSeries } from '../utils/review'

type ActionStatus = 'VERIFIED' | 'PENDING'

interface ActionToggle {
  actionId: number
  reportId: number
  status: ActionStatus
}

const route = useRoute()
const router = useRouter()
const { navigate } = useViewTransition()

const reports = ref<ReviewReport[]>([])
const current = ref<ReviewReport | null>(null)
const loading = ref(false)
const error = ref('')
const busyId = ref<number | null>(null)
const deleteTarget = ref<ReviewReport | null>(null)
const deleting = ref(false)

const reportId = computed(() => {
  const raw = route.params.id
  const id = Number(Array.isArray(raw) ? raw[0] : raw)
  return Number.isFinite(id) && id > 0 ? id : null
})

const preview = ref<{ postActionState: (value: ActionToggle) => void } | null>(null)
const storyPayload = computed(() =>
  toStoryPayload(reports.value, current.value?.id ?? reportId.value, 'app'),
)
const trend = computed(() => trendSeries(reports.value))
const trendChart = computed(() => {
  const points = trend.value
  const max = Math.max(1, ...points.map((item) => item.value))
  const step = points.length > 1 ? 260 / (points.length - 1) : 0
  const dots = points.map((item, index) => ({
    ...item,
    x: 20 + index * step,
    y: 70 - (item.value / max) * 52,
  }))
  return { max, dots, line: dots.map((dot) => `${dot.x},${dot.y}`).join(' ') }
})

async function load(): Promise<void> {
  loading.value = true
  error.value = ''
  try {
    reports.value = await reviewApi.list()
    current.value = reportId.value ? await reviewApi.get(reportId.value) : null
  } catch (err) {
    error.value = friendlyError(err)
    current.value = null
  } finally {
    loading.value = false
  }
}

async function confirmDelete(keepProfile: boolean): Promise<void> {
  if (!deleteTarget.value) return
  deleting.value = true
  const target = deleteTarget.value
  try {
    const result = await reviewApi.remove(target.id, keepProfile)
    const suffix = result.profile_claims_removed
      ? `，同时清掉了 ${result.profile_claims_removed} 条画像结论`
      : keepProfile ? '，画像保留着' : ''
    workspace.notify(`复盘已删除${suffix}`, 'success')
    deleteTarget.value = null
    if (current.value?.id === target.id) {
      await navigate({ name: 'reports' })
    }
    await load()
  } catch (err) {
    workspace.notify(friendlyError(err), 'error')
  } finally {
    deleting.value = false
  }
}

onMounted(load)
watch(reportId, () => {
  window.scrollTo({ top: 0, behavior: 'smooth' })
  void load()
})

function openReport(id: number): void {
  navigate({ name: 'report-detail', params: { id } })
}

function goBack(): void {
  navigate({ name: 'reports' })
}

async function applyActionToggle(value: ActionToggle): Promise<void> {
  if (busyId.value !== null) return
  busyId.value = value.actionId
  error.value = ''
  const request =
    value.status === 'VERIFIED'
      ? reviewApi.verifyAction(value.actionId)
      : reviewApi.reopenAction(value.actionId)
  const updated = await request.catch((err: unknown) => {
    error.value = friendlyError(err)
    console.error(err)
    return null
  })
  busyId.value = null
  if (!updated) {
    preview.value?.postActionState({
      actionId: value.actionId,
      reportId: value.reportId,
      status: value.status === 'VERIFIED' ? 'PENDING' : 'VERIFIED',
    })
    return
  }
  const action = reports.value
    .flatMap((report) => report.action_items)
    .find((item) => item.id === value.actionId)
  if (action) Object.assign(action, updated)
  preview.value?.postActionState({
    actionId: value.actionId,
    reportId: value.reportId,
    status: updated.status === 'VERIFIED' ? 'VERIFIED' : 'PENDING',
  })
}

async function giveFeedback(item: ReviewItem, decision: 'AGREE' | 'DISAGREE'): Promise<void> {
  if (busyId.value !== null) return
  busyId.value = item.id
  error.value = ''
  try {
    const updated = await reviewApi.feedback(item.id, decision)
    item.feedback = updated.feedback
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busyId.value = null
  }
}

function exportReport(): void {
  if (!current.value) return
  const html = renderInteractiveReportHtml(
    toStoryPayload(reports.value, current.value.id, 'export'),
  )
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = `Cairn成长复盘-${current.value.created_at.slice(0, 10)}.html`
  link.click()
  URL.revokeObjectURL(link.href)
}
</script>

<template>
  <div class="report-view relative min-h-full">
    <div class="pointer-events-none absolute inset-0 overflow-hidden">
      <div class="absolute -left-20 top-8 h-72 w-72 rounded-full bg-brand/10 blur-3xl animate-float"></div>
      <div class="absolute -right-20 top-56 h-72 w-72 rounded-full bg-brand-teal/10 blur-3xl animate-float" style="animation-delay: -3s"></div>
    </div>

    <div class="relative mx-auto w-full max-w-[960px] px-5 pb-24 pt-12">
      <div class="mb-7 flex flex-wrap items-end justify-between gap-4 animate-fade-up">
        <div>
          <div class="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
            <BookOpen :size="22" />
          </div>
          <h1 class="text-[30px] font-semibold tracking-tight text-ink">
            {{ reportId ? '我的复盘记录' : '复盘记录' }}
          </h1>
          <p class="mt-2 text-[14px] text-[#7a839a]">
            {{ reportId && current
              ? `记于 ${friendlyDate(current.created_at)} · 把这一段看清楚，也把下一步定下来`
              : `一共 ${reports.length} 份记录，随时回来翻一翻` }}
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button v-if="reportId" type="button" class="btn ghost small" @click="goBack">
            <ArrowLeft :size="14" class="mr-1 inline" /> 全部记录
          </button>
          <button v-if="reportId && current" type="button" class="btn ghost small" @click="exportReport">
            <Download :size="14" class="mr-1 inline" /> 导出这份记录
          </button>
          <button v-if="reportId && current" type="button" class="btn ghost small !text-[#b42318] hover:!border-[#b42318]/40" @click="deleteTarget = current">
            <Trash2 :size="14" class="mr-1 inline" /> 删除这份复盘
          </button>
        </div>
      </div>

      <p v-if="error" class="mb-5 rounded-[14px] border border-red-100 bg-red-50 px-4 py-3 text-[13px] text-[#b42318]">{{ error }}</p>

      <div v-if="loading" class="flex items-center gap-2 rounded-[20px] border border-white/80 bg-white/85 px-6 py-14 text-[13px] text-[#7a839a] shadow-soft">
        <LoaderCircle :size="16" class="animate-spin text-brand" /> 正在取回你的复盘…
      </div>

      <template v-else-if="!reportId">
        <div v-if="!reports.length" class="rounded-[20px] border border-dashed border-[#dfe3ee] bg-white/70 px-6 py-16 text-center shadow-soft">
          <FileText :size="28" class="mx-auto mb-3 text-brand/60" />
          <p class="text-[15px] font-medium text-ink">还没有复盘记录</p>
          <p class="mt-1.5 text-[13px] text-[#8b93a7]">回到对话页交给我一份对话文件，就能生成第一份看得见的复盘</p>
          <button type="button" class="btn small mt-5 tactile ui-focus-ring" @click="navigate({ name: 'home' })">去对话</button>
        </div>

        <div v-else class="space-y-4">
          <div class="grid gap-3 sm:grid-cols-2">
            <div
              v-for="report in reports"
              :key="report.id"
              class="group rounded-[18px] border border-white/80 bg-white/85 p-5 text-left shadow-soft backdrop-blur-sm transition-all hover:-translate-y-0.5 hover:border-brand/30"
            >
              <button type="button" class="w-full text-left" @click="openReport(report.id)">
                <div class="mb-3 flex items-center justify-between gap-2">
                  <p class="text-[15px] font-semibold text-ink">{{ friendlyDate(report.created_at) }}</p>
                  <span class="rounded-full px-2.5 py-1 text-[11px] font-semibold" :class="report.status === 'DONE' ? 'bg-teal-50 text-[#0f766e]' : 'bg-[#fff5e6] text-[#b45309]'">
                    {{ friendlyReportStatus(report.status) }}
                  </span>
                </div>
                <div class="flex flex-wrap gap-2 text-[11px] text-[#5b6478]">
                  <span class="rounded-full bg-[#f1f4f9] px-2.5 py-1">回看 {{ Number(report.overview?.dialogue_count) || 0 }} 段对话</span>
                  <span class="rounded-full bg-[#f1f4f9] px-2.5 py-1">{{ sectionItems(report, 'key_event').length }} 件值得回看</span>
                  <span class="rounded-full bg-[#f1f4f9] px-2.5 py-1">{{ report.action_items.length }} 个行动项</span>
                </div>
                <p v-if="comparisonText(report)" class="mt-3 line-clamp-2 text-[12px] leading-relaxed text-[#7a839a]">
                  {{ comparisonText(report) }}
                </p>
              </button>
              <div class="mt-4 flex items-center justify-between">
                <button type="button" class="flex items-center gap-1 text-[12px] font-semibold text-brand" @click="openReport(report.id)">
                  打开看看 <ArrowRight :size="13" class="transition-transform group-hover:translate-x-0.5" />
                </button>
                <button type="button" class="flex items-center gap-1 text-[11px] font-medium text-[#9aa2b4] transition hover:text-[#b42318]" @click="deleteTarget = report">
                  <Trash2 :size="12" /> 删除
                </button>
              </div>
            </div>
          </div>

          <section v-if="trend.length > 1" class="rounded-[20px] border border-white/80 bg-white/85 p-6 shadow-soft">
            <div class="mb-3 flex items-center gap-2">
              <BarChart3 :size="16" class="text-brand" />
              <h2 class="text-[16px] font-semibold text-ink">回看的对话数变化</h2>
            </div>
            <svg viewBox="0 0 300 80" class="h-24 w-full" preserveAspectRatio="none">
              <line x1="20" y1="70" x2="280" y2="70" stroke="#e4e8f0" stroke-width="1" />
              <polyline :points="trendChart.line" fill="none" stroke="#4f46e5" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
              <circle v-for="(dot, index) in trendChart.dots" :key="index" :cx="dot.x" :cy="dot.y" r="3.5" fill="#14b8a6" />
            </svg>
            <div class="mt-2 flex justify-between text-[11px] text-[#9aa2b4]">
              <span>{{ trend[0].label }}</span>
              <span>最多 {{ trendChart.max }} 段</span>
              <span>{{ trend[trend.length - 1].label }}</span>
            </div>
          </section>
        </div>
      </template>

      <template v-else-if="current">
        <p v-if="current.status !== 'DONE'" class="mb-4 rounded-[14px] border border-[#b45309]/20 bg-[#fff9ee] px-4 py-3 text-[13px] leading-relaxed text-[#7a4a12]">
          这次复盘没能完整生成，互动版会按已经记录下来的内容展示。可以回到对话页换个模型再试一次。
        </p>
        <InteractiveReportView
          ref="preview"
          :payload="storyPayload"
          @action-toggle="applyActionToggle"
        />
      </template>

      <div v-else class="rounded-[20px] border border-dashed border-[#dfe3ee] bg-white/70 px-6 py-16 text-center shadow-soft">
        <FileText :size="28" class="mx-auto mb-3 text-brand/60" />
        <p class="text-[15px] font-medium text-ink">没有找到这份复盘</p>
        <button type="button" class="btn small mt-5" @click="goBack">看看全部记录</button>
      </div>

      <p class="mt-10 text-center text-[11px] text-[#b0b6c4]">记录留在这里，随时回来对照自己走过的一段路</p>
    </div>

    <DeleteConfirmDialog
      :open="Boolean(deleteTarget)"
      title="删除这份复盘？"
      :description="`「${deleteTarget ? friendlyDate(deleteTarget.created_at) : ''}」的复盘删除后无法恢复，请确认下面画像的处理方式。`"
      :busy="deleting"
      @close="deleteTarget = null"
      @confirm="confirmDelete"
    />
  </div>
</template>
