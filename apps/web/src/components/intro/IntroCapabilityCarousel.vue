<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ArrowLeft, ArrowRight } from 'lucide-vue-next'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'
import type { IntroFeature } from '../../data/intro'

const props = defineProps<{ features: IntroFeature[] }>()

const { reducedMotion } = usePointerCapabilities()
const track = ref<HTMLElement | null>(null)
const progress = ref(0)
const paused = ref(false)
let timer = 0
let observer: IntersectionObserver | null = null
let inView = false

const canPrev = computed(() => progress.value > 0.02)
const canNext = computed(() => progress.value < 0.98)

function updateProgress(): void {
  const el = track.value
  if (!el) return
  const max = el.scrollWidth - el.clientWidth
  progress.value = max > 0 ? el.scrollLeft / max : 0
}

function stepWidth(): number {
  const card = track.value?.querySelector<HTMLElement>('.intro-carousel-slide')
  return (card?.offsetWidth ?? 420) + 16
}

function scrollByDirection(direction: 1 | -1): void {
  track.value?.scrollBy({
    left: direction * stepWidth(),
    behavior: reducedMotion.value ? 'auto' : 'smooth',
  })
}

function onKeydown(event: KeyboardEvent): void {
  if (event.key === 'ArrowLeft') {
    event.preventDefault()
    scrollByDirection(-1)
  } else if (event.key === 'ArrowRight') {
    event.preventDefault()
    scrollByDirection(1)
  }
}

onMounted(() => {
  updateProgress()
  const el = track.value
  el?.addEventListener('scroll', updateProgress, { passive: true })
  window.addEventListener('resize', updateProgress)

  if (!reducedMotion.value && typeof IntersectionObserver !== 'undefined' && el) {
    observer = new IntersectionObserver(
      (entries) => {
        inView = entries.some((entry) => entry.isIntersecting)
      },
      { threshold: 0.25 },
    )
    observer.observe(el)
    timer = window.setInterval(() => {
      if (!inView || paused.value) return
      const t = track.value
      if (!t) return
      const max = t.scrollWidth - t.clientWidth
      if (t.scrollLeft >= max - 4) t.scrollTo({ left: 0, behavior: 'smooth' })
      else scrollByDirection(1)
    }, 4000)
  }
})

onBeforeUnmount(() => {
  track.value?.removeEventListener('scroll', updateProgress)
  window.removeEventListener('resize', updateProgress)
  observer?.disconnect()
  window.clearInterval(timer)
})
</script>

<template>
  <div class="mt-8">
    <div
      ref="track"
      class="intro-carousel"
      role="region"
      aria-label="产品能力"
      tabindex="0"
      @keydown="onKeydown"
      @mouseenter="paused = true"
      @mouseleave="paused = false"
      @focusin="paused = true"
      @focusout="paused = false"
    >
      <article v-for="feature in props.features" :key="feature.title" class="intro-carousel-slide">
        <div class="intro-card flex h-full flex-col p-6">
          <div class="flex items-start justify-between">
            <span class="intro-feature-icon"><component :is="feature.icon" :size="20" /></span>
            <span class="intro-card-index">{{ feature.index }}</span>
          </div>
          <h3 class="intro-serif mt-5 text-[18px] font-semibold">{{ feature.title }}</h3>
          <p class="mt-2.5 text-[13px] leading-relaxed text-[color:var(--muted)]">{{ feature.desc }}</p>
          <span class="intro-feature-hint">进入能力 <ArrowRight :size="12" /></span>
        </div>
      </article>
    </div>

    <div class="mt-3 flex items-center justify-between gap-4">
      <div class="intro-carousel-progress flex-1" aria-hidden="true">
        <span :style="{ transform: `scaleX(${progress})` }"></span>
      </div>
      <div class="flex items-center gap-2">
        <button type="button" class="intro-carousel-arrow" :disabled="!canPrev" aria-label="上一个能力" @click="scrollByDirection(-1)">
          <ArrowLeft :size="16" />
        </button>
        <button type="button" class="intro-carousel-arrow" :disabled="!canNext" aria-label="下一个能力" @click="scrollByDirection(1)">
          <ArrowRight :size="16" />
        </button>
      </div>
    </div>
  </div>
</template>
