import { nextTick } from 'vue'
import { useRouter, type RouteLocationRaw } from 'vue-router'
import { usePointerCapabilities } from './usePointerCapabilities'

type ViewTransitionDocument = Document & {
  startViewTransition?: (callback: () => Promise<void> | void) => { finished: Promise<void> }
}

export function useViewTransition() {
  const router = useRouter()
  const { finePointer, reducedMotion } = usePointerCapabilities()

  async function navigate(to: RouteLocationRaw): Promise<void> {
    const transitionDocument = document as ViewTransitionDocument
    if (!transitionDocument.startViewTransition || !finePointer.value || reducedMotion.value) {
      await router.push(to)
      return
    }
    await transitionDocument.startViewTransition(async () => {
      await router.push(to)
      await nextTick()
    }).finished
  }

  return { navigate }
}
