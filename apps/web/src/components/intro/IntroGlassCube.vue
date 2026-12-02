<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { createGlassCubeScene, type GlassCubeScene } from '../../webgl/createGlassCubeScene'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'
import type { IntroJourneyStep } from '../../data/intro'

const props = defineProps<{
  activeIndex: number
  activeStep: IntroJourneyStep | null
}>()
const emit = defineEmits<{ stepChange: [index: number] }>()

const stage = ref<HTMLElement | null>(null)
const canvas = ref<HTMLCanvasElement | null>(null)
const { reducedMotion } = usePointerCapabilities()

let scene: GlassCubeScene | null = null
let scrollFrame = 0
let suppressFocus = false
const failed = ref(false)

function updateReveal(): void {
  scrollFrame = 0
  const el = stage.value
  if (!el) return
  const rect = el.getBoundingClientRect()
  const viewportCenter = window.innerHeight / 2
  const elementCenter = rect.top + rect.height / 2
  const distance = Math.abs(elementCenter - viewportCenter) / (window.innerHeight * 0.75)
  const opacity = Math.max(0, Math.min(1, 1 - distance))
  el.style.opacity = String(opacity)
  scene?.setVisible(opacity > 0.02)
}

function onScroll(): void {
  if (!scrollFrame) scrollFrame = requestAnimationFrame(updateReveal)
}

function syncStep(): void {
  const step = props.activeStep
  if (!scene || !step) return
  scene.setHeadline([step.title, ''])
  if (suppressFocus) {
    suppressFocus = false
    return
  }
  scene.focusStep(props.activeIndex)
}

onMounted(() => {
  if (!canvas.value || reducedMotion.value) {
    failed.value = true
    return
  }
  scene = createGlassCubeScene(canvas.value, {
    onReady: () => {
      failed.value = false
      syncStep()
    },
    onStepChange: (index) => {
      if (index === props.activeIndex) return
      suppressFocus = true
      emit('stepChange', index)
    },
  })
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('resize', onScroll, { passive: true })
  updateReveal()
})

watch(() => [props.activeIndex, props.activeStep?.title], syncStep)

onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll)
  window.removeEventListener('resize', onScroll)
  cancelAnimationFrame(scrollFrame)
  scene?.dispose()
  scene = null
})
</script>

<template>
  <div ref="stage" class="glass-cube-stage" :class="{ 'is-failed': failed }">
    <canvas ref="canvas" class="glass-cube-canvas" aria-label="可拖拽旋转的玻璃立方体"></canvas>
    <div v-if="failed && activeStep" class="glass-cube-fallback" aria-hidden="true">
      <span>{{ activeStep.title }}</span>
    </div>
    <div v-if="activeStep" class="glass-cube-info" aria-live="polite">
      <span class="glass-cube-info-index">{{ activeStep.index }} / 06</span>
      <p class="glass-cube-info-title">{{ activeStep.title }}</p>
      <p class="glass-cube-info-desc">{{ activeStep.desc }}</p>
      <p class="glass-cube-info-detail">{{ activeStep.detail }}</p>
    </div>
    <p class="glass-cube-caption">拖动立方体 · 换个角度看成长</p>
  </div>
</template>

<style scoped>
.glass-cube-stage {
  position: relative;
  width: 100%;
  height: min(540px, 70vw);
  min-height: 400px;
  border-radius: 22px;
  overflow: hidden;
  background: linear-gradient(135deg, #4f46e5 0%, #6d5df6 52%, #14b8a6 100%);
  box-shadow: 0 18px 48px rgba(79, 70, 229, 0.2), inset 0 0 0 1px rgba(255, 255, 255, 0.22);
  opacity: 0;
  transition: opacity 0.25s ease-out;
}

.glass-cube-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
  cursor: grab;
  touch-action: none;
}
.glass-cube-canvas:active {
  cursor: grabbing;
}

.glass-cube-fallback {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ffffff;
  font-size: clamp(36px, 6vw, 64px);
  font-weight: 800;
  letter-spacing: 0.02em;
}

.glass-cube-info {
  position: absolute;
  left: 20px;
  right: 20px;
  bottom: 46px;
  text-align: center;
  color: #ffffff;
  pointer-events: none;
}
.glass-cube-info-index {
  font-size: 11px;
  letter-spacing: 0.16em;
  opacity: 0.7;
}
.glass-cube-info-title {
  margin: 4px 0 2px;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  font-size: 18px;
  font-weight: 600;
}
.glass-cube-info-desc {
  margin: 0;
  font-size: 12px;
  opacity: 0.82;
}
.glass-cube-info-detail {
  margin: 4px 0 0;
  font-size: 12px;
  opacity: 0.72;
  line-height: 1.5;
}

.glass-cube-caption {
  position: absolute;
  left: 50%;
  bottom: 14px;
  transform: translateX(-50%);
  margin: 0;
  color: rgba(255, 255, 255, 0.6);
  font-size: 11px;
  letter-spacing: 0.12em;
  white-space: nowrap;
  pointer-events: none;
}

@media (prefers-reduced-motion: reduce) {
  .glass-cube-stage {
    opacity: 1 !important;
    transition: none;
  }
}
</style>
