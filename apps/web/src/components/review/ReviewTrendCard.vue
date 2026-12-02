<script setup lang="ts">
import { computed, ref } from 'vue'
import { BarChart3 } from 'lucide-vue-next'
import type { TrendPoint } from '../../utils/review'

const props = defineProps<{ trend: TrendPoint[] }>()

const activeIndex = ref(Math.max(0, props.trend.length - 1))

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

function heightOf(value: number): number {
  return Math.max(10, Math.round((value / max.value) * 100))
}

function deltaOf(index: number): string {
  if (index <= 0) return '首次记录'
  const delta = props.trend[index].value - props.trend[index - 1].value
  if (delta > 0) return `较上次 +${delta} 段`
  if (delta < 0) return `较上次 -${Math.abs(delta)} 段`
  return '与上次持平'
}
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

    <div v-if="trend.length === 1" class="review-trend-single">
      <span class="review-trend-single-date">{{ trend[0].label }}</span>
      <span class="review-trend-single-value">{{ trend[0].value }} 段对话</span>
      <span class="review-trend-single-note">再完成一次复盘，这里会出现变化曲线。</span>
    </div>

    <template v-else>
      <div class="review-trend-plot">
        <div class="review-trend-bars">
          <button
            v-for="(point, index) in trend"
            :key="index"
            type="button"
            class="review-trend-bar"
            :class="{ 'is-active': index === activeIndex }"
            :aria-label="`${point.label}，回看 ${point.value} 段对话`"
            @mouseenter="activeIndex = index"
            @focus="activeIndex = index"
          >
            <span
              class="review-trend-bar-fill"
              :style="{ height: `${heightOf(point.value)}%`, '--i': index }"
            ></span>
          </button>
        </div>
        <div class="review-trend-axis">
          <span>{{ trend[0].label }}</span>
          <span>{{ trend[trend.length - 1].label }}</span>
        </div>
      </div>

      <div class="review-trend-detail" aria-live="polite">
        <span class="review-trend-detail-date">{{ activePoint.label }}</span>
        <span class="review-trend-detail-count">{{ activePoint.value }} 段对话</span>
        <span class="review-trend-detail-delta">{{ deltaOf(activeIndex) }}</span>
      </div>
    </template>
  </section>
</template>

<style scoped>
.review-trend {
  --trend-ink: #191713;
  --trend-muted: #6f6a61;
  --trend-accent: #315b52;
  --trend-bar: #d8e1dc;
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

.review-trend-plot {
  margin-top: 18px;
}

.review-trend-bars {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  height: 132px;
  padding: 10px 6px 0;
  border-bottom: 1px solid var(--trend-line);
}

.review-trend-bar {
  flex: 1;
  height: 100%;
  display: flex;
  align-items: flex-end;
  padding: 0;
  border: 0;
  background: transparent;
  cursor: pointer;
}

.review-trend-bar-fill {
  width: 100%;
  min-height: 10px;
  border-radius: 1px 1px 0 0;
  background: var(--trend-bar);
  transform-origin: bottom;
  animation: trend-grow 0.55s cubic-bezier(0.16, 1, 0.3, 1) both;
  animation-delay: calc(var(--i, 0) * 55ms);
  transition: background 0.2s ease;
}

.review-trend-bar.is-active .review-trend-bar-fill {
  background: var(--trend-accent);
}

.review-trend-bar:hover .review-trend-bar-fill,
.review-trend-bar:focus-visible .review-trend-bar-fill {
  background: var(--trend-accent);
}

.review-trend-axis {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 11px;
  color: var(--trend-muted);
}

.review-trend-detail {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-top: 14px;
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

.review-trend-single {
  margin-top: 18px;
  padding: 20px;
  border: 1px solid var(--trend-line);
  border-radius: 2px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.review-trend-single-date {
  font-size: 12px;
  color: var(--trend-muted);
}

.review-trend-single-value {
  font-family: 'Songti SC', 'STSong', 'SimSun', Georgia, serif;
  font-size: 32px;
  font-weight: 600;
  color: var(--trend-ink);
}

.review-trend-single-note {
  font-size: 12px;
  color: var(--trend-muted);
}

@keyframes trend-grow {
  from {
    transform: scaleY(0);
  }
  to {
    transform: scaleY(1);
  }
}

@media (prefers-reduced-motion: reduce) {
  .review-trend-bar-fill {
    animation: none;
    transition: none;
  }
}
</style>
