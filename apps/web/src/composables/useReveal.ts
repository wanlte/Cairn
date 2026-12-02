import { onBeforeUnmount, onMounted, type Ref } from 'vue'

interface RevealOptions {
  threshold?: number
  staggerStep?: number
  reducedMotion?: boolean
}

/**
 * 滚动出场：观察 root 下所有 [data-reveal] 元素，进入视口时加 `is-visible`。
 * 通过 `data-reveal-index` 配合 CSS 变量 `--reveal-delay` 实现 stagger。
 */
export function useReveal(
  root: Ref<HTMLElement | null>,
  options: RevealOptions = {},
): void {
  const { threshold = 0.12, staggerStep = 70, reducedMotion = false } = options
  let observer: IntersectionObserver | null = null

  onMounted(() => {
    const host = root.value
    if (!host) return
    const nodes = Array.from(host.querySelectorAll<HTMLElement>('[data-reveal]'))

    if (reducedMotion || typeof IntersectionObserver === 'undefined') {
      nodes.forEach((node) => node.classList.add('is-visible'))
      return
    }

    nodes.forEach((node) => {
      const index = Number(node.dataset.revealIndex ?? 0)
      if (index > 0) node.style.setProperty('--reveal-delay', `${index * staggerStep}ms`)
    })

    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return
          const target = entry.target as HTMLElement
          target.classList.add('is-visible')
          observer?.unobserve(target)
        })
      },
      { threshold },
    )

    nodes.forEach((node) => observer?.observe(node))
  })

  onBeforeUnmount(() => observer?.disconnect())
}
