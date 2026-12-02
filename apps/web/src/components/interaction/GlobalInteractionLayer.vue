<script setup lang="ts">
import { onBeforeUnmount, onMounted } from 'vue'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'
import { useRipple } from '../../composables/useRipple'

const { finePointer, reducedMotion } = usePointerCapabilities()
const { create } = useRipple()

function onPointerDown(event: PointerEvent): void {
  if (!finePointer.value || reducedMotion.value) return
  const target = event.target as HTMLElement | null
  if (target?.closest('input, textarea, select, [contenteditable="true"]')) return
  const host = target?.closest(
    'button, a, [role="button"], .btn, .hover-reveal, [data-ripple]',
  ) as HTMLElement | null
  if (!host || host.hasAttribute('disabled') || host.dataset.noRipple === 'true') return
  create(event as unknown as MouseEvent, host)
}

onMounted(() => {
  window.addEventListener('pointerdown', onPointerDown, { passive: true })
})

onBeforeUnmount(() => {
  window.removeEventListener('pointerdown', onPointerDown)
})
</script>

<template>
  <!-- 自定义光标已按需求移除，恢复系统鼠标；全局层仅保留涟漪反馈 -->
</template>
