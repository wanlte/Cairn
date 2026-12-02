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
const activeDot = computed(() =>
  Math.min(props.features.length - 1, Math.round(progress.value * (props.features.length - 1))),
)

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

function scrollToIndex(index: number): void {
  const el = track.value
  const card = el?.children[index] as HTMLElement | undefined
  card?.scrollIntoView({
    behavior: reducedMotion.value ? 'auto' : 'smooth',
    inline: 'center',
    block: 'nearest',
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
        <div class="hover-reveal tactile group flex h-full flex-col rounded-[22px] border border-white bg-white/85 p-6 shadow-soft backdrop-blur-sm">
          <span class="mb-4 inline-flex w-fit rounded-full bg-brand/10 px-2.5 py-1 text-[11px] font-semibold text-brand">{{ feature.index }}</span>
          <span class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-brand/15 to-brand-teal/15 text-brand transition-transform group-hover:scale-110">
            <component :is="feature.icon" :size="20" />
          </span>
          <h3 class="mt-4 text-[17px] font-semibold text-ink">{{ feature.title }}</h3>
          <p class="mt-2 text-[13px] leading-relaxed text-muted">{{ feature.desc }}</p>
          <span class="reveal-on-hover mt-3 inline-flex items-center gap-1 text-[12px] font-semibold text-brand">了解更多 <ArrowRight :size="12" /></span>
        </div>
      </article>
    </div>

    <div class="mt-3 flex items-center justify-between gap-4">
      <div class="flex flex-1 items-center gap-2" role="tablist" aria-label="能力导航">
        <button
          v-for="(feature, index) in props.features"
          :key="feature.title"
          type="button"
          role="tab"
          class="intro-carousel-dot"
          :class="{ 'is-active': index === activeDot }"
          :aria-label="`第 ${index + 1} 个能力：${feature.title}`"
          :aria-selected="index === activeDot"
          @click="scrollToIndex(index)"
        ></button>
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
