<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { BarChart3 } from 'lucide-vue-next'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'
import type { IntroMetric } from '../../data/intro'

const props = defineProps<{ metrics: IntroMetric[] }>()

const { reducedMotion } = usePointerCapabilities()
const active = ref(0)
const display = ref(0)
const paused = ref(false)
let countFrame = 0
let timer = 0

const current = computed(() => props.metrics[active.value] ?? props.metrics[0])

function animateCount(value: number): void {
  cancelAnimationFrame(countFrame)
  if (reducedMotion.value) {
    display.value = value
    return
  }
  const from = display.value
  const start = performance.now()
  const tick = (now: number): void => {
    const progress = Math.min(1, (now - start) / 900)
    const eased = 1 - Math.pow(1 - progress, 3)
    display.value = Math.round(from + (value - from) * eased)
    if (progress < 1) countFrame = requestAnimationFrame(tick)
  }
  countFrame = requestAnimationFrame(tick)
}

function show(index: number): void {
  active.value = index
  animateCount(props.metrics[index]?.value ?? 0)
}

onMounted(() => {
  animateCount(current.value.value)
  if (!reducedMotion.value) {
    timer = window.setInterval(() => {
      if (paused.value) return
      show((active.value + 1) % props.metrics.length)
    }, 3200)
  }
})

onBeforeUnmount(() => {
  cancelAnimationFrame(countFrame)
  window.clearInterval(timer)
})
</script>

<template>
  <div class="intro-card p-7 sm:p-10" data-reveal @mouseenter="paused = true" @mouseleave="paused = false">
    <div class="flex items-center gap-2 text-[12px] font-semibold tracking-wider text-[color:var(--accent-2)]">
      <BarChart3 :size="14" /> 真实系统规模 · Real Scale
    </div>

    <div class="mt-8 flex flex-wrap items-end gap-x-12 gap-y-8">
      <div class="min-w-[220px]">
        <p class="intro-metric-value">
          {{ display }}<span class="intro-metric-suffix">{{ current.suffix }}</span>
        </p>
        <p class="mt-4 text-[15px] text-[color:var(--ink)]">{{ current.label }}</p>
        <p class="mt-1 text-[12px] text-[color:var(--muted)]">{{ current.note }}</p>
      </div>

      <div class="flex flex-1 flex-wrap gap-2">
        <button
          v-for="(metric, index) in props.metrics"
          :key="metric.label"
          type="button"
          class="intro-metric-tab"
          :class="{ 'is-active': index === active }"
          @click="show(index)"
        >
          {{ metric.label }}
        </button>
      </div>
    </div>

    <p class="mt-9 border-t border-[color:var(--line)] pt-4 text-[12px] text-[color:var(--faint)]">
      数字来自产品已完成的迭代与结构，不编造用户量或营收。
    </p>
  </div>
</template>
