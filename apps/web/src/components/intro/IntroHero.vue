<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { ArrowRight, CheckCircle2, Sparkles } from 'lucide-vue-next'
import { usePointerCapabilities } from '../../composables/usePointerCapabilities'

defineProps<{ ctaLabel: string }>()
const emit = defineEmits<{ cta: [] }>()

const { finePointer, reducedMotion } = usePointerCapabilities()
const hero = ref<HTMLElement | null>(null)
const glow = ref<HTMLElement | null>(null)
let mouseFrame = 0
let heroRect: DOMRect | null = null
const point = { x: 0, y: 0 }

const highlights = ['五段式复盘', '成长画像', '证据可追溯', '本地知识库', '离线分享']

function refreshHeroRect(): void {
  heroRect = hero.value?.getBoundingClientRect() ?? null
}

function onMouseMove(event: PointerEvent): void {
  if (reducedMotion.value || !finePointer.value || !hero.value) return
  if (!heroRect) refreshHeroRect()
  if (!heroRect) return
  point.x = Math.min(Math.max(event.clientX - heroRect.left, 0), heroRect.width)
  point.y = Math.min(Math.max(event.clientY - heroRect.top, 0), heroRect.height)
  if (mouseFrame) return
  mouseFrame = requestAnimationFrame(() => {
    const rect = heroRect
    if (!rect) return
    const orb = glow.value
    if (orb) orb.style.transform = `translate3d(${point.x - 210}px, ${point.y - 210}px, 0)`
    hero.value?.style.setProperty('--intro-px', `${(point.x / rect.width - 0.5) * 18}px`)
    hero.value?.style.setProperty('--intro-py', `${(point.y / rect.height - 0.5) * 18}px`)
    mouseFrame = 0
  })
}

onMounted(() => {
  refreshHeroRect()
  window.addEventListener('resize', refreshHeroRect, { passive: true })
})

onBeforeUnmount(() => {
  cancelAnimationFrame(mouseFrame)
  window.removeEventListener('resize', refreshHeroRect)
})
</script>

<template>
  <section
    ref="hero"
    class="relative mx-auto flex max-w-[1180px] flex-col overflow-hidden px-5 pb-20 pt-20 lg:flex-row lg:items-center lg:gap-12"
    @pointerenter="refreshHeroRect"
    @pointermove.passive="onMouseMove"
  >
    <div ref="glow" class="pointer-events-none absolute left-1/2 top-1/2 h-[420px] w-[420px] rounded-full bg-brand/20 blur-3xl"></div>

    <div class="relative z-10 max-w-[660px]">
      <p class="mb-4 inline-flex items-center gap-2 rounded-full bg-brand/10 px-3 py-1 text-[12px] font-semibold text-brand">
        <Sparkles :size="13" /> AI 对话复盘 · 本地知识库 · 成长档案
      </p>
      <h1 class="vt-title text-[40px] font-semibold leading-[1.18] tracking-tight sm:text-[52px]">
        把散落的对话与文件，<br />变成<span class="bg-gradient-to-r from-brand to-brand-teal bg-clip-text text-transparent">看得见的成长故事</span>
      </h1>
      <p class="mt-5 max-w-[560px] text-[15px] leading-[1.9] text-muted">
        导入对话，或接入本地文件夹。Cairn 帮你整理成能检索、能追问、能回看证据的复盘报告与知识库。不是冷冰冰的评分，而是让你一眼看懂这段时间的自己。
      </p>

      <div class="mt-8 flex flex-wrap items-center gap-3">
        <button type="button" class="tactile ui-focus-ring inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-brand to-brand-teal px-6 py-3 text-[14px] font-semibold text-white shadow-glow" @click="emit('cta')">
          {{ ctaLabel }} <ArrowRight :size="16" />
        </button>
        <a href="#journey" class="rounded-full border border-line bg-white/80 px-5 py-3 text-[14px] font-semibold text-muted transition-colors hover:border-brand/40 hover:text-brand">看看怎么运作</a>
      </div>

      <div class="mt-10 flex flex-wrap gap-3 text-[12px] text-muted">
        <span v-for="tag in highlights" :key="tag" class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">{{ tag }}</span>
      </div>
    </div>

    <div class="intro-hero-card hover-reveal relative z-10 mt-14 hidden w-[360px] shrink-0 lg:block">
      <div class="rounded-[28px] border border-white bg-white/80 p-5 shadow-soft backdrop-blur-xl">
        <div class="flex items-center justify-between text-[12px] text-muted">
          <span>本周成长故事</span><span class="rounded-full bg-brand/10 px-2 py-1 text-brand">互动版</span>
        </div>
        <h2 class="mt-4 text-[19px] font-semibold">从急着下结论，到先补上验证</h2>
        <div class="mt-5 space-y-3">
          <div class="rounded-2xl bg-canvas p-3">
            <p class="text-[11px] text-muted">发生了什么</p>
            <p class="mt-1 text-[13px]">三次讨论都围绕同一个上线判断</p>
          </div>
          <div class="rounded-2xl bg-brand/5 p-3">
            <p class="text-[11px] text-brand">想法的变化</p>
            <p class="mt-1 text-[13px]">先验证，再决定</p>
          </div>
        </div>
        <div class="mt-5 flex items-center gap-2 text-[12px] text-teal">
          <CheckCircle2 :size="15" /> 证据都在，结论可回看
        </div>
      </div>
    </div>
  </section>
</template>
