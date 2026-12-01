<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import {
  ArrowRight,
  Database,
  FolderInput,
  LoaderCircle,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from 'lucide-vue-next'
import { analysisApi, insightsApi, samplesApi, timelineApi } from '../api/client'
import DataToolsDrawer, { type DataToolKey } from '../components/DataToolsDrawer.vue'
import SourceImportPanel from '../components/SourceImportPanel.vue'
import type {
  Coverage,
  DesirabilityFlag,
  DriftCurve,
  RelationGraph,
  TimelineEvent,
} from '../types'
import { friendlyError } from '../utils/friendly'

const coverage = ref<Coverage | null>(null)
const events = ref<TimelineEvent[]>([])
const flags = ref<DesirabilityFlag[]>([])
const curve = ref<DriftCurve>({ points: [], total_snapshots: 0 })
const graph = ref<RelationGraph>({ nodes: [], edges: [] })
const lowPrecisionCount = ref(0)
const loading = ref(false)
const error = ref('')
const tools = ref<InstanceType<typeof DataToolsDrawer> | null>(null)
const showEmptyImport = ref(false)

async function load(): Promise<void> {
  loading.value = true
  error.value = ''
  try {
    const [sample, timeline, desirability, drift, relations] = await Promise.all([
      samplesApi.coverage(),
      timelineApi.events(undefined, 200),
      analysisApi.desirability(),
      insightsApi.drift(),
      insightsApi.graph(),
    ])
    coverage.value = sample
    events.value = timeline.items
    flags.value = desirability
    curve.value = drift
    graph.value = relations
    lowPrecisionCount.value = timeline.low_precision_count
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loading.value = false
  }
}

async function rebuildGraph(): Promise<void> {
  loading.value = true
  error.value = ''
  try {
    await insightsApi.rebuildGraph()
    graph.value = await insightsApi.graph()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loading.value = false
  }
}

const hasData = computed(
  () => events.value.length > 0 || (coverage.value?.scenarios ?? 0) > 0 || (coverage.value?.sources ?? 0) > 0,
)
const recordCount = computed(() => events.value.length)
const topicCount = computed(() => coverage.value?.scenarios ?? 0)
const sourceCount = computed(() => coverage.value?.sources ?? 0)
const lastRecord = computed(() => {
  const dated = events.value.filter((item) => item.occurred_at)
  return dated[0]?.occurred_at?.slice(0, 10) || '还没有带日期的记录'
})

function scoreText(score: number | undefined): string {
  if (score == null) return '还没检查'
  return `${Math.round(score <= 1 ? score * 100 : score)}%`
}

const coverageText = computed(() => {
  const item = coverage.value
  if (!item) return '还没检查'
  return `${item.level} · ${scoreText(item.score)}`
})

interface Recommendation {
  label: string
  key: DataToolKey
  why: string
}

const recommendations = computed<Recommendation[]>(() => {
  if (!hasData.value) {
    return [{ label: '导入对话', key: 'import', why: '先把手里的对话带进来' }]
  }
  const list: Recommendation[] = []
  if (coverage.value?.low_confidence) {
    list.push({ label: '补一条“如果当时……”', key: 'counterfactual', why: '有几处证据还不够确定' })
  }
  if (flags.value.length) {
    list.push({ label: '看看这几段表达', key: 'desirability', why: `有 ${flags.value.length} 段记录里的说法值得再想想` })
  }
  if (curve.value.total_snapshots < 2) {
    list.push({ label: '生成复盘', key: 'plan', why: '再攒一次画像，就能看出变化' })
  } else {
    list.push({ label: '看看想法怎么变了', key: 'drift', why: '已经有几次画像记录了' })
  }
  return list.slice(0, 3)
})

const headline = computed(() => {
  if (loading.value && !coverage.value) return '正在看看你手里有哪些记录…'
  if (!hasData.value) return '还没有记录。先导入几段对话，这里就会开始回答你的四个问题。'
  const next = recommendations.value[0]?.label || '导入对话'
  return `你已经记录了 ${recordCount.value} 条对话，覆盖 ${topicCount.value} 个主题；最值得先做的是${next}。`
})

function openTool(key: DataToolKey): void {
  tools.value?.choose(key)
}

onMounted(load)
</script>

<template>
  <div class="relative min-h-screen overflow-hidden bg-canvas px-5 pb-12 pt-10">
    <div class="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-brand/10 blur-3xl" />
    <div class="pointer-events-none absolute -left-20 top-40 h-64 w-64 rounded-full bg-brand-teal/10 blur-3xl" />

    <div class="relative mx-auto max-w-[1000px]">
      <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <span class="flex h-11 w-11 items-center justify-center rounded-[14px] bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
            <Database :size="20" />
          </span>
          <div>
            <h1 class="text-[30px] font-semibold tracking-tight text-ink">我的数据</h1>
            <p class="mt-0.5 text-[13px] text-muted">四个问题，一眼看清现在和下一步。</p>
          </div>
        </div>
        <button type="button" class="btn ghost small" :disabled="loading" @click="load">
          <LoaderCircle v-if="loading" :size="14" class="animate-spin" />
          <RefreshCw v-else :size="14" />
          重新检查
        </button>
      </div>

      <p v-if="error" class="mb-4 rounded-[14px] border border-red-100 bg-red-50 px-4 py-2.5 text-[13px] text-[#b42318]">
        {{ error }}
      </p>

      <div class="mb-5 grid gap-3 sm:grid-cols-3">
        <router-link to="/data/sources" class="group rounded-2xl border border-[#dff5f0] bg-gradient-to-br from-[#f4fffc] to-white p-4 transition-all hover:-translate-y-0.5 hover:shadow-soft">
          <p class="text-[11px] font-semibold tracking-wider text-[#0f9f8c]">LOCAL INTAKE</p><p class="mt-1.5 text-sm font-semibold text-ink">接入中心</p><p class="mt-1 text-xs text-muted">扫描本地会话，预览后入库</p>
        </router-link>
        <router-link to="/data/vault" class="group rounded-2xl border border-[#e5e5ff] bg-gradient-to-br from-[#f8f7ff] to-white p-4 transition-all hover:-translate-y-0.5 hover:shadow-soft">
          <p class="text-[11px] font-semibold tracking-wider text-brand">OPEN FORMAT</p><p class="mt-1.5 text-sm font-semibold text-ink">Vault 导出</p><p class="mt-1 text-xs text-muted">生成可带走的 MD 与 JSON</p>
        </router-link>
        <router-link to="/data/graph" class="group rounded-2xl border border-[#e6edf7] bg-gradient-to-br from-[#f7faff] to-white p-4 transition-all hover:-translate-y-0.5 hover:shadow-soft">
          <p class="text-[11px] font-semibold tracking-wider text-[#64748b]">EVIDENCE GRAPH</p><p class="mt-1.5 text-sm font-semibold text-ink">图谱探索</p><p class="mt-1 text-xs text-muted">点击节点，回到证据与报告</p>
        </router-link>
      </div>

      <div class="mb-5 rounded-[20px] border border-white bg-gradient-to-br from-white/95 to-[#eef0ff]/80 px-6 py-5 shadow-glow animate-fade-up">
        <p class="flex items-center gap-2 text-[11px] font-semibold tracking-[.14em] text-brand">
          <Sparkles :size="13" /> 一句话结论
        </p>
        <p class="mt-2 text-[18px] font-semibold leading-relaxed text-ink">{{ headline }}</p>
      </div>

      <div v-if="!hasData && !loading" class="rounded-[20px] border border-white/80 bg-white/85 p-8 text-center shadow-soft animate-fade-up">
        <span class="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-brand/10 text-brand">
          <FolderInput :size="22" />
        </span>
        <p class="mt-4 text-[16px] font-semibold text-ink">从一段对话开始</p>
        <p class="mt-1.5 text-[13px] text-muted">把聊天记录、日记或笔记带进来，剩下的问题系统会替你回答。</p>
        <button type="button" class="btn small mt-5" @click="showEmptyImport = !showEmptyImport">
          导入对话 <ArrowRight :size="14" class="ml-1 inline" />
        </button>
        <div v-if="showEmptyImport" class="mt-5 text-left animate-fade-up">
          <SourceImportPanel @imported="load" />
        </div>
      </div>

      <template v-else>
        <div class="grid gap-4 md:grid-cols-2">
          <section class="card animate-fade-up">
            <div class="card-head">
              <div>
                <h2 class="text-[17px] font-semibold text-ink">我现在有什么数据</h2>
                <p class="mt-1 text-[12px] text-muted">手里已经攒下的记录</p>
              </div>
              <span class="badge gray"><Database :size="12" class="mr-1 inline" />{{ recordCount }}</span>
            </div>
            <div class="mt-4 grid grid-cols-3 gap-3 text-center">
              <div class="rounded-[12px] bg-[#f8fafc] py-3">
                <p class="text-[20px] font-semibold text-ink">{{ recordCount }}</p>
                <p class="mt-0.5 text-[11px] text-muted">条记录</p>
              </div>
              <div class="rounded-[12px] bg-[#f8fafc] py-3">
                <p class="text-[20px] font-semibold text-ink">{{ topicCount }}</p>
                <p class="mt-0.5 text-[11px] text-muted">个主题</p>
              </div>
              <div class="rounded-[12px] bg-[#f8fafc] py-3">
                <p class="text-[20px] font-semibold text-ink">{{ sourceCount }}</p>
                <p class="mt-0.5 text-[11px] text-muted">种来源</p>
              </div>
            </div>
            <p class="mt-3 text-[12px] text-muted">最近一条：{{ lastRecord }}</p>
            <div class="mt-4 border-t border-[#eef0f6] pt-3">
              <button type="button" class="btn ghost small" @click="openTool('import')">导入更多对话 <ArrowRight :size="13" class="ml-1 inline" /></button>
            </div>
          </section>

          <section class="card animate-fade-up" style="animation-delay: .06s">
            <div class="card-head">
              <div>
                <h2 class="text-[17px] font-semibold text-ink">数据够不够用</h2>
                <p class="mt-1 text-[12px] text-muted">哪些地方还值得补一补</p>
              </div>
              <span class="badge" :class="coverage?.low_confidence ? 'amber' : 'gray'">
                <ShieldCheck :size="12" class="mr-1 inline" />{{ coverageText }}
              </span>
            </div>
            <div class="mt-4 space-y-2 text-[13px]">
              <p class="flex justify-between rounded-[12px] bg-[#f8fafc] px-3.5 py-2.5">
                <span class="text-muted">证据还不够确定的地方</span>
                <span class="font-semibold" :class="coverage?.low_confidence ? 'text-[#b45309]' : 'text-[#0f766e]'">
                  {{ coverage?.low_confidence ? '有' : '暂时没有' }}
                </span>
              </p>
              <p class="flex justify-between rounded-[12px] bg-[#f8fafc] px-3.5 py-2.5">
                <span class="text-muted">时间不够精确的记录</span>
                <span class="font-semibold text-ink">{{ lowPrecisionCount }} 条</span>
              </p>
              <p class="flex justify-between rounded-[12px] bg-[#f8fafc] px-3.5 py-2.5">
                <span class="text-muted">值得再想想的表达</span>
                <span class="font-semibold text-ink">{{ flags.length }} 段</span>
              </p>
            </div>
            <div class="mt-4 border-t border-[#eef0f6] pt-3">
              <button type="button" class="btn ghost small" @click="openTool('coverage')">看看记录够不够 <ArrowRight :size="13" class="ml-1 inline" /></button>
            </div>
          </section>

          <section class="card animate-fade-up" style="animation-delay: .12s">
            <div class="card-head">
              <div>
                <h2 class="text-[17px] font-semibold text-ink">最近发生了什么变化</h2>
                <p class="mt-1 text-[12px] text-muted">时间线、画像和主题的变化</p>
              </div>
              <span class="badge gray"><TrendingUp :size="12" class="mr-1 inline" />{{ curve.total_snapshots }} 次画像</span>
            </div>
            <div v-if="events.length" class="mt-4 space-y-2">
              <div v-for="item in events.slice(0, 5)" :key="item.id" class="rounded-[12px] bg-[#f8fafc] px-3.5 py-2.5">
                <p class="truncate text-[13px] font-medium text-ink">{{ item.title }}</p>
                <p class="mt-0.5 text-[11px] text-muted">{{ item.occurred_at?.slice(0, 10) || '时间不确定' }}</p>
              </div>
            </div>
            <p v-else class="mt-4 text-[13px] text-muted">还没有能排进时间线的事件。</p>
            <p class="mt-3 text-[12px] text-muted">人和主题的关系：{{ graph.nodes.length }} 个节点</p>
            <div class="mt-4 border-t border-[#eef0f6] pt-3">
              <button type="button" class="btn ghost small" @click="openTool('timeline')">看看最近发生了什么 <ArrowRight :size="13" class="ml-1 inline" /></button>
            </div>
          </section>

          <section class="card animate-fade-up" style="animation-delay: .18s">
            <div class="card-head">
              <div>
                <h2 class="text-[17px] font-semibold text-ink">我下一步该做什么</h2>
                <p class="mt-1 text-[12px] text-muted">根据现在的数据，挑最要紧的做</p>
              </div>
              <span class="badge green">{{ recommendations.length }} 件事</span>
            </div>
            <div class="mt-4 space-y-2">
              <button
                v-for="item in recommendations"
                :key="item.key"
                type="button"
                class="flex w-full items-center justify-between gap-3 rounded-[12px] border border-[#eef0f6] px-3.5 py-3 text-left transition-colors hover:border-brand/30 hover:bg-brand/5"
                @click="openTool(item.key)"
              >
                <span class="min-w-0">
                  <span class="block text-[13px] font-semibold text-ink">{{ item.label }}</span>
                  <span class="mt-0.5 block text-[11px] text-muted">{{ item.why }}</span>
                </span>
                <ArrowRight :size="14" class="shrink-0 text-brand" />
              </button>
            </div>
          </section>
        </div>

        <DataToolsDrawer
          ref="tools"
          :coverage="coverage"
          :events="events"
          :low-precision-count="lowPrecisionCount"
          :flags="flags"
          :curve-points="curve.points"
          :graph="graph"
          :loading="loading"
          @rebuild="rebuildGraph"
          @imported="load"
        />
      </template>
    </div>
  </div>
</template>
