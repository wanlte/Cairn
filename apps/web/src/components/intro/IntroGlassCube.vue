<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { createGlassCubeScene, type GlassCubeScene } from '../../webgl/createGlassCubeScene'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'

const stage = ref<HTMLElement | null>(null)
const canvas = ref<HTMLCanvasElement | null>(null)
const { reducedMotion } = usePointerCapabilities()

let scene: GlassCubeScene | null = null
let scrollFrame = 0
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

onMounted(() => {
  if (!canvas.value || reducedMotion.value) {
    failed.value = true
    return
  }
  scene = createGlassCubeScene(canvas.value, {
    onReady: () => {
      failed.value = false
    },
  })
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('resize', onScroll, { passive: true })
  updateReveal()
})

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
    <div v-if="failed" class="glass-cube-fallback" aria-hidden="true">
      <span>从记录</span><span>到成长</span>
    </div>
    <p class="glass-cube-caption">拖动立方体 · 换个角度看成长</p>
  </div>
</template>

<style scoped>
.glass-cube-stage {
  position: relative;
  width: 100%;
  height: min(460px, 56vw);
  min-height: 320px;
  border-radius: 22px;
  overflow: hidden;
  background: #141210;
  box-shadow: 0 18px 48px rgba(23, 32, 51, 0.14);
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
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.15em;
  color: #f3efe7;
  font-size: clamp(36px, 6vw, 72px);
  font-weight: 800;
  letter-spacing: 0.02em;
}

.glass-cube-caption {
  position: absolute;
  left: 50%;
  bottom: 16px;
  transform: translateX(-50%);
  margin: 0;
  color: rgba(243, 239, 231, 0.62);
  font-size: 12px;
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
