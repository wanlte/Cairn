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
  const { threshold = 0, staggerStep = 70, reducedMotion = false } = options
  let observer: IntersectionObserver | null = null
  let fallbackTimer = 0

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

    const reveal = (target: HTMLElement): void => {
      target.classList.add('is-visible')
      observer?.unobserve(target)
    }

    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) reveal(entry.target as HTMLElement)
        })
      },
      { threshold, rootMargin: '0px 0px 40px 0px' },
    )

    nodes.forEach((node) => observer?.observe(node))

    // 兜底：锚点跳转或快速滚动时，进入过视口的元素也必须显示；全部显示后停止轮询
    fallbackTimer = window.setInterval(() => {
      let remaining = 0
      nodes.forEach((node) => {
        if (node.classList.contains('is-visible')) return
        if (node.getBoundingClientRect().top < window.innerHeight + 40) reveal(node)
        else remaining += 1
      })
      if (remaining === 0) window.clearInterval(fallbackTimer)
    }, 250)
  })

  onBeforeUnmount(() => {
    observer?.disconnect()
    window.clearInterval(fallbackTimer)
  })
}
