<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'
import { useRipple } from '../../composables/useRipple'

const { finePointer, reducedMotion } = usePointerCapabilities()
const { create } = useRipple()
const dot = ref<HTMLElement | null>(null)
const ring = ref<HTMLElement | null>(null)
const interactive = ref(false)
const visible = ref(false)
const point = { x: 0, y: 0 }
let frame = 0

function move(): void {
  if (dot.value) dot.value.style.transform = `translate3d(${point.x}px, ${point.y}px, 0)`
  if (ring.value) ring.value.style.transform = `translate3d(${point.x}px, ${point.y}px, 0)`
  frame = 0
}

function onPointerMove(event: PointerEvent): void {
  if (!finePointer.value || reducedMotion.value) return
  point.x = event.clientX
  point.y = event.clientY
  visible.value = true
  const target = event.target as HTMLElement | null
  interactive.value = Boolean(target?.closest('button, a, [role="button"], .btn, .hover-reveal'))
  if (!frame) frame = requestAnimationFrame(move)
}

function onPointerLeave(event: PointerEvent): void {
  if (event.relatedTarget === null) visible.value = false
}

function onPointerDown(event: PointerEvent): void {
  if (!finePointer.value || reducedMotion.value) return
  const target = event.target as HTMLElement | null
  if (target?.closest('input, textarea, select, [contenteditable="true"]')) return
  const host = target?.closest('button, a, [role="button"], .btn, .hover-reveal, [data-ripple]') as HTMLElement | null
  if (!host || host.hasAttribute('disabled') || host.dataset.noRipple === 'true') return
  create(event as unknown as MouseEvent, host)
}

watch(
  () => [finePointer.value, reducedMotion.value],
  ([enabled, reduced]) => {
    document.documentElement.classList.toggle('custom-cursor', Boolean(enabled && !reduced))
  },
  { immediate: true },
)

onMounted(() => {
  window.addEventListener('pointermove', onPointerMove, { passive: true })
  window.addEventListener('pointerdown', onPointerDown, { passive: true })
  document.addEventListener('pointerleave', onPointerLeave)
})

onBeforeUnmount(() => {
  cancelAnimationFrame(frame)
  window.removeEventListener('pointermove', onPointerMove)
  window.removeEventListener('pointerdown', onPointerDown)
  document.removeEventListener('pointerleave', onPointerLeave)
  document.documentElement.classList.remove('custom-cursor')
})
</script>

<template>
  <Teleport to="body">
    <template v-if="finePointer && !reducedMotion">
      <div
        ref="ring"
        class="custom-cursor-ring"
        :class="{ 'is-interactive': interactive }"
        :style="{ opacity: visible ? 1 : 0 }"
      />
      <div
        ref="dot"
        class="custom-cursor-dot"
        :style="{ opacity: visible ? 1 : 0 }"
      />
    </template>
  </Teleport>
</template>
