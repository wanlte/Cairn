<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { BarChart3 } from 'lucide-vue-next'
import type { TrendPoint } from '../../utils/review'

const props = defineProps<{ trend: TrendPoint[] }>()

const chartRef = ref<HTMLElement | null>(null)
const width = ref(640)
const height = 190
const pad = { top: 20, right: 28, bottom: 30, left: 36 }
const activeIndex = ref(Math.max(0, props.trend.length - 1))
let resizeObserver: ResizeObserver | null = null

const max = computed(() => Math.max(1, ...props.trend.map((item) => item.value)))
const activePoint = computed(
  () => props.trend[activeIndex.value] ?? props.trend[props.trend.length - 1],
)

const summary = computed(() => {
  const points = props.trend
  if (points.length < 2) return { type: 'flat', text: '仅有一次记录' }
  const delta = points[points.length - 1].value - points[points.length - 2].value
  if (delta > 0) return { type: 'up', text: `较上次 +${delta} 段` }
  if (delta < 0) return { type: 'down', text: `较上次 -${Math.abs(delta)} 段` }
  return { type: 'flat', text: '与上次持平' }
})

const points = computed(() => {
  const count = props.trend.length
  const usableW = width.value - pad.left - pad.right
  const usableH = height - pad.top - pad.bottom
  return props.trend.map((item, index) => ({
    x: count === 1 ? pad.left + usableW / 2 : pad.left + (index / (count - 1)) * usableW,
    y: pad.top + (1 - item.value / max.value) * usableH,
    ...item,
  }))
})

const linePath = computed(() => {
  const pts = points.value
  if (!pts.length) return ''
  let d = `M ${pts[0].x} ${pts[0].y}`
  for (let i = 0; i < pts.length - 1; i += 1) {
    const p0 = pts[i - 1] ?? pts[i]
    const p1 = pts[i]
    const p2 = pts[i + 1]
    const p3 = pts[i + 2] ?? pts[i + 1]
    const cp1x = p1.x + (p2.x - p0.x) / 6
    const cp1y = p1.y + (p2.y - p0.y) / 6
    const cp2x = p2.x - (p3.x - p1.x) / 6
    const cp2y = p2.y - (p3.y - p1.y) / 6
    d += ` C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${p2.x} ${p2.y}`
  }
  return d
})

const areaPath = computed(() => {
  const pts = points.value
  if (pts.length < 2) return ''
  const baseY = height - pad.bottom
  return `${linePath.value} L ${pts[pts.length - 1].x} ${baseY} L ${pts[0].x} ${baseY} Z`
})

const gridLines = computed(() => {
  const usableH = height - pad.top - pad.bottom
  return [pad.top, pad.top + usableH / 2, height - pad.bottom]
})

function deltaOf(index: number): string {
  if (index <= 0) return '首次记录'
  const delta = props.trend[index].value - props.trend[index - 1].value
  if (delta > 0) return `较上次 +${delta} 段`
  if (delta < 0) return `较上次 -${Math.abs(delta)} 段`
  return '与上次持平'
}

onMounted(() => {
  if (chartRef.value) {
    width.value = Math.max(320, chartRef.value.clientWidth)
    if (typeof ResizeObserver !== 'undefined') {
      resizeObserver = new ResizeObserver((entries) => {
        const entry = entries[0]
        if (entry) width.value = Math.max(320, entry.contentRect.width)
      })
      resizeObserver.observe(chartRef.value)
    }
  }
})

onBeforeUnmount(() => resizeObserver?.disconnect())
</script>

<template>
  <section class="review-trend rounded-[20px] border border-white/80 bg-white/85 p-6 shadow-soft">
    <div class="review-trend-head">
      <div class="flex items-center gap-2">
        <BarChart3 :size="16" class="text-[#315b52]" />
        <h2 class="review-trend-title">回看的对话数变化</h2>
      </div>
      <div class="flex items-center gap-3">
        <span class="review-trend-summary" :class="summary.type">{{ summary.text }}</span>
        <span class="review-trend-max">峰值 {{ max }} 段</span>
      </div>
    </div>

    <div ref="chartRef" class="review-trend-chart">
      <svg
        :viewBox="`0 0 ${width} ${height}`"
        :width="width"
        :height="height"
        class="block w-full"
        role="img"
        aria-label="回看的对话数折线图"
      >
        <defs>
          <linearGradient id="review-trend-area" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#315b52" stop-opacity="0.22" />
            <stop offset="100%" stop-color="#315b52" stop-opacity="0" />
          </linearGradient>
        </defs>

        <line
          v-for="(gy, index) in gridLines"
          :key="index"
          :x1="pad.left"
          :y1="gy"
          :x2="width - pad.right"
          :y2="gy"
          class="review-trend-grid"
        />
        <text :x="pad.left - 10" :y="pad.top + 4" text-anchor="end" class="review-trend-axis-label">{{ max }}</text>
        <text :x="pad.left - 10" :y="height - pad.bottom + 4" text-anchor="end" class="review-trend-axis-label">0</text>

        <path v-if="areaPath" :d="areaPath" fill="url(#review-trend-area)" />
        <path v-if="points.length > 1" :d="linePath" class="review-trend-line" />

        <g
          v-for="(point, index) in points"
          :key="index"
          class="review-trend-point"
          tabindex="0"
          role="button"
          :aria-label="`${point.label}，回看 ${point.value} 段对话`"
          @mouseenter="activeIndex = index"
          @focus="activeIndex = index"
        >
          <circle :cx="point.x" :cy="point.y" r="13" fill="transparent" />
          <circle
            :cx="point.x"
            :cy="point.y"
            :r="index === activeIndex ? 5.5 : 4"
            :fill="index === activeIndex ? '#315b52' : '#ffffff'"
            stroke="#315b52"
            stroke-width="2"
          />
          <text v-if="index === activeIndex" :x="point.x" :y="point.y - 14" text-anchor="middle" class="review-trend-value-label">{{ point.value }}</text>
        </g>

        <text :x="pad.left" :y="height - 8" class="review-trend-axis-label">{{ trend[0].label }}</text>
        <text :x="width - pad.right" :y="height - 8" text-anchor="end" class="review-trend-axis-label">{{ trend[trend.length - 1].label }}</text>
      </svg>
    </div>

    <div class="review-trend-detail" aria-live="polite">
      <span class="review-trend-detail-date">{{ activePoint.label }}</span>
      <span class="review-trend-detail-count">{{ activePoint.value }} 段对话</span>
      <span class="review-trend-detail-delta">{{ deltaOf(activeIndex) }}</span>
    </div>
  </section>
</template>

<style scoped>
.review-trend {
  --trend-ink: #191713;
  --trend-muted: #6f6a61;
  --trend-accent: #315b52;
  --trend-line: #e6e1d6;
}

.review-trend-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.review-trend-title {
  margin: 0;
  font-family: 'Songti SC', 'STSong', 'SimSun', Georgia, serif;
  font-size: 16px;
  font-weight: 600;
  color: var(--trend-ink);
}

.review-trend-summary {
  font-size: 12px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid var(--trend-line);
  color: var(--trend-muted);
}
.review-trend-summary.up {
  color: #315b52;
  border-color: #315b52;
  background: rgba(49, 91, 82, 0.06);
}
.review-trend-summary.down {
  color: #b42318;
  border-color: #b42318;
  background: rgba(180, 35, 24, 0.05);
}

.review-trend-max {
  font-size: 12px;
  color: var(--trend-muted);
}

.review-trend-chart {
  margin-top: 14px;
  overflow: hidden;
}

.review-trend-grid {
  stroke: var(--trend-line);
  stroke-width: 1;
  stroke-dasharray: 3 4;
}

.review-trend-axis-label {
  fill: #9a9387;
  font-size: 11px;
}

.review-trend-line {
  fill: none;
  stroke: var(--trend-accent);
  stroke-width: 2.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.review-trend-point {
  cursor: pointer;
  outline: none;
}
.review-trend-point:focus-visible circle:nth-child(2) {
  stroke-width: 3;
}

.review-trend-value-label {
  fill: var(--trend-ink);
  font-size: 12px;
  font-weight: 600;
}

.review-trend-detail {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-top: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--trend-line);
}

.review-trend-detail-date {
  font-family: 'Songti SC', 'STSong', 'SimSun', Georgia, serif;
  font-size: 13px;
  color: var(--trend-ink);
}

.review-trend-detail-count {
  font-size: 13px;
  font-weight: 600;
  color: var(--trend-ink);
}

.review-trend-detail-delta {
  font-size: 12px;
  color: var(--trend-muted);
}

@media (prefers-reduced-motion: reduce) {
  .review-trend-point circle {
    transition: none;
  }
}
</style>
