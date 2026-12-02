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
  <div
    class="rounded-[28px] border border-white bg-gradient-to-br from-[#eef0ff] via-white to-[#e7f6f3] p-8 shadow-soft sm:p-12"
    data-reveal
    @mouseenter="paused = true"
    @mouseleave="paused = false"
  >
    <div class="flex items-center gap-2 text-[12px] font-semibold text-brand"><BarChart3 :size="15" /> 真实系统规模</div>
    <div class="mt-8 flex flex-wrap items-end gap-6">
      <div class="min-w-[220px]">
        <p class="text-[68px] font-semibold leading-none tracking-tight text-ink">{{ display }}<span class="ml-1 text-[24px] text-brand">{{ current.suffix }}</span></p>
        <p class="mt-3 text-[15px] text-muted">{{ current.label }}</p>
      </div>
      <div class="flex flex-1 flex-wrap gap-2">
        <button
          v-for="(metric, index) in props.metrics"
          :key="metric.label"
          type="button"
          class="rounded-full px-4 py-2 text-[12px] font-semibold transition-all"
          :class="index === active ? 'bg-brand text-white shadow-glow' : 'bg-white text-muted hover:text-brand'"
          @click="show(index)"
        >
          {{ metric.label }}
        </button>
      </div>
    </div>
    <p class="mt-8 text-[12px] text-muted">数字来自产品已完成的迭代与结构，不编造用户量或营收。</p>
  </div>
</template>
