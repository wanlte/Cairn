import { onBeforeUnmount, onMounted, ref } from 'vue'

export function usePointerCapabilities() {
  const finePointer = ref(false)
  const reducedMotion = ref(false)
  let pointerQuery: MediaQueryList | null = null
  let motionQuery: MediaQueryList | null = null

  const update = (): void => {
    finePointer.value = Boolean(pointerQuery?.matches)
    reducedMotion.value = Boolean(motionQuery?.matches)
  }

  if (typeof window !== 'undefined') {
    pointerQuery = window.matchMedia('(hover: hover) and (pointer: fine)')
    motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    update()
  }

  onMounted(() => {
    pointerQuery?.addEventListener('change', update)
    motionQuery?.addEventListener('change', update)
  })

  onBeforeUnmount(() => {
    pointerQuery?.removeEventListener('change', update)
    motionQuery?.removeEventListener('change', update)
  })

  return { finePointer, reducedMotion }
}
