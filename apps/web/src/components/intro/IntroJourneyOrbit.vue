<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'
import type { IntroJourneyStep } from '../../data/intro'
import IntroGlassCube from './IntroGlassCube.vue'

const props = defineProps<{ journey: IntroJourneyStep[] }>()

const { reducedMotion } = usePointerCapabilities()
const orbit = ref<HTMLElement | null>(null)
const activeIndex = ref(0)
const paused = ref(false)
let timer = 0
let observer: IntersectionObserver | null = null
let inView = false

const activeStep = computed(() => props.journey[activeIndex.value] ?? props.journey[0] ?? null)

const orbitCards = computed(() =>
  props.journey.map((step, index) => {
    const angle = ((-90 + index * 60) * Math.PI) / 180
    return {
      step,
      index,
      x: Math.round(Math.cos(angle) * 440),
      y: Math.round(Math.sin(angle) * 336),
    }
  }),
)

function setActive(index: number): void {
  activeIndex.value = index
}

function onKeydown(event: KeyboardEvent, index: number): void {
  let next = index
  if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % props.journey.length
  else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + props.journey.length) % props.journey.length
  else if (event.key === 'Home') next = 0
  else if (event.key === 'End') next = props.journey.length - 1
  else return
  event.preventDefault()
  setActive(next)
  const buttons = orbit.value?.querySelectorAll<HTMLButtonElement>('.orbit-card')
  buttons?.[next]?.focus()
}

onMounted(() => {
  if (reducedMotion.value) return
  const el = orbit.value
  if (el && typeof IntersectionObserver !== 'undefined') {
    observer = new IntersectionObserver(
      (entries) => {
        inView = entries.some((entry) => entry.isIntersecting)
      },
      { threshold: 0.2 },
    )
    observer.observe(el)
  }
  timer = window.setInterval(() => {
    if (!inView || paused.value || !props.journey.length) return
    activeIndex.value = (activeIndex.value + 1) % props.journey.length
  }, 4200)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  window.clearInterval(timer)
})
</script>

<template>
  <div
    ref="orbit"
    class="journey-orbit"
    @mouseenter="paused = true"
    @mouseleave="paused = false"
    @focusin="paused = true"
    @focusout="paused = false"
  >
    <div
      class="orbit-stage"
      @pointerdown="paused = true"
      @pointerup="paused = false"
      @pointercancel="paused = false"
    >
      <IntroGlassCube :active-index="activeIndex" :active-step="activeStep" @step-change="setActive" />
    </div>

    <div class="orbit-cards">
      <button
        v-for="item in orbitCards"
        :key="item.step.title"
        type="button"
        class="orbit-card"
        :class="{ 'is-active': item.index === activeIndex }"
        :style="{ '--orbit-x': `${item.x}px`, '--orbit-y': `${item.y}px` }"
        :aria-label="`步骤 ${item.step.index}：${item.step.title}`"
        :aria-pressed="item.index === activeIndex"
        @click="setActive(item.index)"
        @mouseenter="setActive(item.index)"
        @focus="setActive(item.index)"
        @keydown="onKeydown($event, item.index)"
      >
        <span class="orbit-card-index">{{ item.step.index }}</span>
        <span class="orbit-card-icon"><component :is="item.step.icon" :size="18" /></span>
        <span class="orbit-card-title">{{ item.step.title }}</span>
        <span class="orbit-card-desc">{{ item.step.desc }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.journey-orbit {
  position: relative;
  margin-top: 36px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr);
  gap: 48px;
  align-items: center;
  min-height: 560px;
}

.orbit-stage {
  order: 2;
}

.orbit-cards {
  order: 1;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.orbit-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  padding: 16px 18px;
  min-height: 118px;
  text-align: left;
  border: 1px solid #e4e8f0;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.86);
  box-shadow: 0 8px 24px rgba(23, 32, 51, 0.05);
  cursor: pointer;
  transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
}
.orbit-card:hover,
.orbit-card:focus-visible {
  transform: translateY(-2px);
  border-color: rgba(79, 70, 229, 0.42);
  outline: none;
}
.orbit-card.is-active {
  border-color: #4f46e5;
  box-shadow: 0 14px 32px rgba(79, 70, 229, 0.16);
  transform: translateY(-2px);
}

.orbit-card-index {
  position: absolute;
  right: 14px;
  top: 12px;
  font-family: Georgia, 'Songti SC', serif;
  font-size: 12px;
  color: #9aa2b4;
}
.orbit-card.is-active .orbit-card-index {
  color: #4f46e5;
}
.orbit-card-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: #eef0ff;
  color: #4f46e5;
  margin-bottom: 4px;
}
.orbit-card.is-active .orbit-card-icon {
  background: #4f46e5;
  color: #ffffff;
}
.orbit-card-title {
  font-size: 16px;
  font-weight: 600;
  color: #172033;
}
.orbit-card-desc {
  font-size: 12px;
  line-height: 1.5;
  color: #667085;
}

@media (min-width: 1180px) {
  .journey-orbit {
    display: block;
    height: 720px;
  }
  .orbit-stage {
    position: absolute;
    left: 50%;
    top: 50%;
    width: 400px;
    transform: translate(-50%, -50%);
    z-index: 2;
  }
  .orbit-cards {
    position: absolute;
    inset: 0;
    display: block;
  }
  .orbit-card {
    position: absolute;
    left: 50%;
    top: 50%;
    width: 210px;
    min-height: 106px;
    transform: translate(calc(-50% + var(--orbit-x)), calc(-50% + var(--orbit-y)));
    transform-origin: center;
  }
  .orbit-card:hover,
  .orbit-card:focus-visible,
  .orbit-card.is-active {
    transform: translate(calc(-50% + var(--orbit-x)), calc(-50% + var(--orbit-y))) scale(1.04);
  }
}

@media (max-width: 860px) {
  .journey-orbit {
    grid-template-columns: 1fr;
    gap: 28px;
    min-height: 0;
  }
  .orbit-stage {
    order: 1;
  }
  .orbit-cards {
    order: 2;
  }
}

@media (max-width: 560px) {
  .orbit-cards {
    grid-template-columns: 1fr;
  }
  .orbit-card {
    min-height: 92px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .orbit-card,
  .orbit-card:hover,
  .orbit-card:focus-visible,
  .orbit-card.is-active {
    transition: none;
    transform: none;
  }
  @media (min-width: 1180px) {
    .orbit-card,
    .orbit-card:hover,
    .orbit-card:focus-visible,
    .orbit-card.is-active {
      transform: translate(calc(-50% + var(--orbit-x)), calc(-50% + var(--orbit-y)));
    }
  }
}
</style>
