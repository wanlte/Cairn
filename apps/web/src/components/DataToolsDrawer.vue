<script lang="ts">
export type DataToolKey =
  | 'coverage'
  | 'counterfactual'
  | 'import'
  | 'timeline'
  | 'desirability'
  | 'drift'
  | 'graph'
  | 'plan'
</script>

<script setup lang="ts">
import { ref } from 'vue'
import { ChevronDown, ChevronUp, RefreshCw, Wrench } from 'lucide-vue-next'
import CounterfactualForm from './CounterfactualForm.vue'
import DriftCurveCard from './DriftCurve.vue'
import PlanBoard from './PlanBoard.vue'
import RelationGraphCard from './RelationGraph.vue'
import SampleCoverageCard from './SampleCoverageCard.vue'
import SourceImportPanel from './SourceImportPanel.vue'
import TimelineList from './TimelineList.vue'
import type {
  Coverage,
  DesirabilityFlag,
  DriftPoint,
  RelationGraph,
  TimelineEvent,
} from '../types'

const props = defineProps<{
  coverage: Coverage | null
  events: TimelineEvent[]
  lowPrecisionCount: number
  flags: DesirabilityFlag[]
  curvePoints: DriftPoint[]
  graph: RelationGraph
  loading: boolean
}>()

const emit = defineEmits<{
  (event: 'rebuild'): void
  (event: 'imported'): void
}>()

const tabs: { key: DataToolKey; label: string }[] = [
  { key: 'import', label: '导入对话' },
  { key: 'coverage', label: '记录够不够' },
  { key: 'desirability', label: '我是不是在说“应该说的话”' },
  { key: 'timeline', label: '最近发生了什么' },
  { key: 'drift', label: '我的想法怎么变了' },
  { key: 'graph', label: '人和主题的关系' },
  { key: 'counterfactual', label: '补一条“如果当时……”' },
  { key: 'plan', label: '接下来做什么' },
]

const open = ref(false)
const tab = ref<DataToolKey>('import')

function choose(key: DataToolKey): void {
  tab.value = key
  open.value = true
}

defineExpose({ choose })
</script>

<template>
  <section class="mt-6 overflow-hidden rounded-[20px] border border-white/80 bg-white/70 shadow-soft backdrop-blur-sm">
    <button
      type="button"
      class="flex w-full items-center justify-between gap-3 px-5 py-4 text-left transition-colors hover:bg-white/60"
      @click="open = !open"
    >
      <span class="flex items-center gap-2 text-[14px] font-semibold text-ink">
        <Wrench :size="16" class="text-brand" /> 更多工具
        <span class="text-[11px] font-normal text-muted">导入、体检、时间线、关系图都在这里</span>
      </span>
      <ChevronUp v-if="open" :size="17" class="shrink-0 text-muted" />
      <ChevronDown v-else :size="17" class="shrink-0 text-muted" />
    </button>

    <div v-if="open" class="border-t border-[#eef0f6] px-5 py-5 animate-fade-up">
      <nav class="mb-4 flex flex-wrap gap-2">
        <button
          v-for="item in tabs"
          :key="item.key"
          type="button"
          class="rounded-full px-3.5 py-1.5 text-[12px] font-semibold transition-all"
          :class="tab === item.key ? 'bg-brand text-white shadow-sm' : 'bg-white/70 text-[#667085] hover:text-brand'"
          @click="tab = item.key"
        >
          {{ item.label }}
        </button>
      </nav>

      <button
        v-if="tab === 'graph'"
        type="button"
        class="btn ghost small mb-3"
        :disabled="loading"
        @click="emit('rebuild')"
      >
        <RefreshCw :size="13" class="mr-1 inline" /> 重建关系
      </button>

      <SampleCoverageCard v-if="tab === 'coverage'" :coverage="coverage" :loading="loading" />
      <CounterfactualForm v-else-if="tab === 'counterfactual'" />
      <SourceImportPanel v-else-if="tab === 'import'" @imported="emit('imported')" />
      <TimelineList v-else-if="tab === 'timeline'" :events="events" :low-precision-count="lowPrecisionCount" />
      <DriftCurveCard v-else-if="tab === 'drift'" :points="curvePoints" />
      <RelationGraphCard v-else-if="tab === 'graph'" :graph="graph" />
      <PlanBoard v-else-if="tab === 'plan'" />
      <section v-else class="card animate-fade-up">
        <div class="card-head">
          <div>
            <h2 class="text-[16px] font-semibold text-ink">我是不是在说“应该说的话”</h2>
            <p class="mt-1 text-[12px] text-muted">这些记录里有些“应该怎么说”的痕迹，值得再想想真实想法。</p>
          </div>
          <span class="badge amber">{{ flags.length }} 段</span>
        </div>
        <div v-if="flags.length" class="list">
          <div v-for="flag in flags" :key="flag.fragment_id" class="list-item">
            <blockquote class="rounded-[12px] border-l-[3px] border-[#b07a4a] bg-[#fcfaf7] px-3.5 py-2.5 text-[13px] leading-relaxed text-ink">
              {{ flag.excerpt || flag.summary }}
            </blockquote>
            <p class="mt-2.5 flex items-start gap-1.5 text-[12px] leading-relaxed text-[#7a6a5c]">
              <span class="mt-0.5 shrink-0 font-semibold text-[#b07a4a]">为什么提示</span>
              <span>{{ flag.why }}</span>
            </p>
            <p class="mt-2 flex items-start gap-1.5 rounded-[11px] bg-[#eef0ff] px-3 py-2 text-[12px] leading-relaxed text-[#4f46e5]">
              <span class="mt-0.5 shrink-0 font-semibold">可以想想</span>
              <span>{{ flag.prompt }}</span>
            </p>
            <div class="mt-2 flex flex-wrap gap-1.5 text-[10px] text-[#9aa2b4]">
              <span>命中：{{ flag.signals.join('、') }}</span>
            </div>
          </div>
        </div>
        <div v-else class="empty">没有发现明显的表达偏差，挺好的。</div>
      </section>
    </div>
  </section>
</template>
