import { onBeforeUnmount } from 'vue'

const MAX_RIPPLES = 12

export function useRipple() {
  const active = new Set<HTMLElement>()
  const timers = new Set<number>()

  function cleanup(dot: HTMLElement, timer: number): void {
    dot.remove()
    active.delete(dot)
    window.clearTimeout(timer)
    timers.delete(timer)
  }

  function create(event: MouseEvent, host: HTMLElement | null = null): void {
    const target = host || (event.currentTarget as HTMLElement | null)
    if (!target || active.size >= MAX_RIPPLES) return
    const rect = target.getBoundingClientRect()
    if (!rect.width || !rect.height) return

    if (!target.classList.contains('ui-ripple-host')) {
      target.classList.add('ui-ripple-host')
    }
    const dot = document.createElement('span')
    const size = Math.max(rect.width, rect.height) * 2
    dot.className = 'ui-ripple-dot'
    dot.style.width = `${size}px`
    dot.style.height = `${size}px`
    dot.style.left = `${event.clientX - rect.left - size / 2}px`
    dot.style.top = `${event.clientY - rect.top - size / 2}px`
    target.appendChild(dot)
    active.add(dot)

    const timer = window.setTimeout(() => cleanup(dot, timer), 620)
    timers.add(timer)
    dot.addEventListener('animationend', () => cleanup(dot, timer), { once: true })
  }

  onBeforeUnmount(() => {
    timers.forEach((timer) => window.clearTimeout(timer))
    timers.clear()
    active.forEach((dot) => dot.remove())
    active.clear()
  })

  return { create }
}
