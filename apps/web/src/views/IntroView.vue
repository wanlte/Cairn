<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Download,
  Layers,
  MessageCircle,
  Shield,
  Sparkles,
  UploadCloud,
} from 'lucide-vue-next'
import { auth } from '../stores/auth'

const router = useRouter()
const hero = ref<HTMLElement | null>(null)
const glow = ref<HTMLElement | null>(null)
const root = ref<HTMLElement | null>(null)
const activeMetric = ref(0)
const displayValue = ref(0)
const paused = ref(false)
const reducedMotion = ref(false)

const metrics = [
  { value: 18, label: '产品迭代里程碑', suffix: '个' },
  { value: 5, label: '复盘叙事段落', suffix: '段' },
  { value: 6, label: '系统评测维度', suffix: '维' },
  { value: 5, label: '协作 Agent', suffix: '位' },
]

const features = [
  { icon: UploadCloud, title: '多平台对话导入', desc: 'Markdown、ZIP 与链接正文统一归一化，散落记录一处收拢。' },
  { icon: BookOpen, title: '五段式成长复盘', desc: '从事件、判断到行动项，把一次回看写成能读懂的故事。' },
  { icon: Layers, title: '成长画像与变化', desc: '五组维度增量更新，保留证据来源，也能看出想法怎么变。' },
  { icon: Shield, title: '证据可追溯', desc: '每条结论都回指原始碎片，未验证的部分不会被硬写成结论。' },
  { icon: MessageCircle, title: '对话式追问', desc: '带着具体问题继续聊，回答只从已有记录里找依据。' },
  { icon: Download, title: '可分享互动报告', desc: '导出自带样式和动效的单文件 HTML，离线打开也能看。' },
]

const journey = [
  { icon: UploadCloud, title: '交给我', desc: '上传对话或粘贴链接' },
  { icon: BookOpen, title: '生成复盘', desc: '五段式结构自动整理' },
  { icon: Layers, title: '读懂变化', desc: '滚动浏览成长故事' },
  { icon: Download, title: '导出分享', desc: '带走一份互动 HTML' },
]

const ctaLabel = computed(() => (auth.isLoggedIn.value ? '回到对话' : '免费开始'))
const ctaTarget = computed(() => (auth.isLoggedIn.value ? 'home' : 'login'))
const currentMetric = computed(() => metrics[activeMetric.value] || metrics[0])

let revealObserver: IntersectionObserver | null = null
let mouseFrame = 0
let countFrame = 0
let carouselTimer = 0
let rippleTimers: number[] = []
const point = { x: 0, y: 0 }

function go(name: 'home' | 'login'): void {
  router.push({ name })
}

function onMouseMove(event: MouseEvent): void {
  if (reducedMotion.value || !hero.value) return
  const rect = hero.value.getBoundingClientRect()
  point.x = event.clientX - rect.left
  point.y = event.clientY - rect.top
  if (mouseFrame) return
  mouseFrame = requestAnimationFrame(() => {
    const orb = glow.value
    if (orb) orb.style.transform = `translate3d(${point.x - 210}px, ${point.y - 210}px, 0)`
    hero.value?.style.setProperty('--intro-px', `${(point.x / rect.width - 0.5) * 18}px`)
    hero.value?.style.setProperty('--intro-py', `${(point.y / rect.height - 0.5) * 18}px`)
    mouseFrame = 0
  })
}

function createRipple(event: MouseEvent): void {
  const host = event.currentTarget as HTMLElement
  const rect = host.getBoundingClientRect()
  const size = Math.max(rect.width, rect.height)
  const dot = document.createElement('span')
  dot.className = 'intro-ripple-dot'
  dot.style.width = `${size}px`
  dot.style.height = `${size}px`
  dot.style.left = `${event.clientX - rect.left - size / 2}px`
  dot.style.top = `${event.clientY - rect.top - size / 2}px`
  host.appendChild(dot)
  const timer = window.setTimeout(() => {
    dot.remove()
    rippleTimers = rippleTimers.filter((item) => item !== timer)
  }, 680)
  rippleTimers.push(timer)
}

function onCta(event: MouseEvent): void {
  createRipple(event)
  go(ctaTarget.value)
}

function animateCount(value: number): void {
  cancelAnimationFrame(countFrame)
  const from = displayValue.value
  const start = performance.now()
  const tick = (now: number): void => {
    const progress = Math.min(1, (now - start) / 900)
    const eased = 1 - Math.pow(1 - progress, 3)
    displayValue.value = Math.round(from + (value - from) * eased)
    if (progress < 1) countFrame = requestAnimationFrame(tick)
  }
  countFrame = requestAnimationFrame(tick)
}

function showMetric(index: number): void {
  activeMetric.value = index
  displayValue.value = 0
  animateCount(metrics[index].value)
}

onMounted(() => {
  reducedMotion.value = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const nodes = root.value?.querySelectorAll('.intro-reveal') || []
  if (reducedMotion.value || !('IntersectionObserver' in window)) {
    nodes.forEach((node) => node.classList.add('is-visible'))
  } else {
    revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return
          entry.target.classList.add('is-visible')
          revealObserver?.unobserve(entry.target)
        })
      },
      { threshold: 0.12 },
    )
    nodes.forEach((node) => revealObserver?.observe(node))
  }
  animateCount(metrics[0].value)
  carouselTimer = window.setInterval(() => {
    if (paused.value) return
    showMetric((activeMetric.value + 1) % metrics.length)
  }, 3200)
})

onBeforeUnmount(() => {
  revealObserver?.disconnect()
  cancelAnimationFrame(mouseFrame)
  cancelAnimationFrame(countFrame)
  window.clearInterval(carouselTimer)
  rippleTimers.forEach((timer) => window.clearTimeout(timer))
})
</script>

<template>
  <div ref="root" class="min-h-screen bg-canvas text-ink">
    <header class="fixed inset-x-0 top-0 z-50 h-[68px] border-b border-white/70 bg-white/80 backdrop-blur-xl">
      <div class="mx-auto flex h-full max-w-[1180px] items-center justify-between px-5">
        <button type="button" class="flex items-center gap-2.5" @click="go(ctaTarget)">
          <span class="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
            <Sparkles :size="18" />
          </span>
          <span class="text-[17px] font-semibold tracking-tight">Cairn</span>
        </button>
        <nav class="hidden items-center gap-5 text-[13px] text-muted md:flex">
          <a href="#features" class="transition-colors hover:text-brand">产品能力</a>
          <a href="#numbers" class="transition-colors hover:text-brand">数字亮点</a>
          <a href="#journey" class="transition-colors hover:text-brand">体验路径</a>
        </nav>
        <button type="button" class="intro-ripple-host inline-flex items-center gap-1.5 overflow-hidden rounded-full bg-brand px-4 py-2 text-[13px] font-semibold text-white shadow-glow transition-transform hover:-translate-y-0.5" @click="onCta" @mouseenter="paused = true" @mouseleave="paused = false">
          {{ ctaLabel }} <ArrowRight :size="14" />
        </button>
      </div>
    </header>

    <main class="pt-[68px]">
      <section
        ref="hero"
        class="relative mx-auto flex max-w-[1180px] flex-col overflow-hidden px-5 pb-20 pt-20 lg:flex-row lg:items-center lg:gap-12"
        @mousemove="onMouseMove"
      >
        <div ref="glow" class="pointer-events-none absolute left-1/2 top-1/2 h-[420px] w-[420px] rounded-full bg-brand/20 blur-3xl"></div>
        <div class="relative z-10 max-w-[660px]">
          <p class="mb-4 inline-flex items-center gap-2 rounded-full bg-brand/10 px-3 py-1 text-[12px] font-semibold text-brand">
            <Sparkles :size="13" /> AI 对话复盘与成长档案
          </p>
          <h1 class="text-[40px] font-semibold leading-[1.18] tracking-tight sm:text-[52px]">
            把散落的 AI 对话，<br />变成<span class="bg-gradient-to-r from-brand to-brand-teal bg-clip-text text-transparent">看得见的成长故事</span>
          </h1>
          <p class="mt-5 max-w-[560px] text-[15px] leading-[1.9] text-muted">
            上传对话、链接或 ZIP，Cairn 帮你整理成有证据、有叙事、能继续追问的复盘报告。不是冷冰冰的评分，而是让你一眼看懂这段时间的自己。
          </p>
          <div class="mt-8 flex flex-wrap items-center gap-3">
            <button type="button" class="intro-ripple-host inline-flex items-center gap-2 overflow-hidden rounded-full bg-gradient-to-r from-brand to-brand-teal px-6 py-3 text-[14px] font-semibold text-white shadow-glow transition-transform hover:-translate-y-0.5" @click="onCta">
              {{ ctaLabel }} <ArrowRight :size="16" />
            </button>
            <a href="#journey" class="rounded-full border border-line bg-white/80 px-5 py-3 text-[14px] font-semibold text-muted transition-colors hover:border-brand/40 hover:text-brand">看看怎么运作</a>
          </div>
          <div class="mt-10 flex flex-wrap gap-3 text-[12px] text-muted">
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">五段式复盘</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">成长画像</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">证据可追溯</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">离线分享</span>
          </div>
        </div>
        <div class="intro-hero-card relative z-10 mt-14 hidden w-[360px] shrink-0 lg:block">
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

      <section id="features" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="intro-reveal eyebrow">CORE CAPABILITIES</p>
        <h2 class="intro-reveal text-[30px] font-semibold">从记录到成长，一条线走完</h2>
        <p class="intro-reveal mt-2 text-[14px] text-muted">每个能力都围绕一件事：让你的复盘能读懂、能追问、能带走。</p>
        <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <button
            v-for="feature in features"
            :key="feature.title"
            type="button"
            class="intro-ripple-host intro-reveal group overflow-hidden rounded-[22px] border border-white bg-white/85 p-6 text-left shadow-soft transition-all duration-300 hover:-translate-y-1.5 hover:border-brand/30 hover:shadow-glow"
            @click="createRipple"
          >
            <span class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-brand/15 to-brand-teal/15 text-brand transition-transform group-hover:scale-110">
              <component :is="feature.icon" :size="20" />
            </span>
            <h3 class="mt-4 text-[17px] font-semibold">{{ feature.title }}</h3>
            <p class="mt-2 text-[13px] leading-relaxed text-muted">{{ feature.desc }}</p>
          </button>
        </div>
      </section>

      <section id="numbers" class="mx-auto max-w-[1180px] px-5 py-16" @mouseenter="paused = true" @mouseleave="paused = false">
        <div class="intro-reveal rounded-[28px] border border-white bg-gradient-to-br from-[#eef0ff] via-white to-[#e7f6f3] p-8 shadow-soft sm:p-12">
          <div class="flex items-center gap-2 text-[12px] font-semibold text-brand"><BarChart3 :size="15" /> 真实系统规模</div>
          <div class="mt-8 flex flex-wrap items-end gap-6">
            <div class="min-w-[220px]">
              <p class="text-[68px] font-semibold leading-none tracking-tight text-ink">{{ displayValue }}<span class="ml-1 text-[24px] text-brand">{{ currentMetric.suffix }}</span></p>
              <p class="mt-3 text-[15px] text-muted">{{ currentMetric.label }}</p>
            </div>
            <div class="flex flex-1 flex-wrap gap-2">
              <button
                v-for="(metric, index) in metrics"
                :key="metric.label"
                type="button"
                class="rounded-full px-4 py-2 text-[12px] font-semibold transition-all"
                :class="index === activeMetric ? 'bg-brand text-white shadow-glow' : 'bg-white text-muted hover:text-brand'"
                @click="showMetric(index)"
              >
                {{ metric.label }}
              </button>
            </div>
          </div>
          <p class="mt-8 text-[12px] text-muted">数字来自产品已完成的迭代与结构，不编造用户量或营收。</p>
        </div>
      </section>

      <section id="journey" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="intro-reveal eyebrow">HOW IT WORKS</p>
        <h2 class="intro-reveal text-[30px] font-semibold">四步，把对话变成故事</h2>
        <div class="mt-8 grid gap-4 md:grid-cols-4">
          <div v-for="(step, index) in journey" :key="step.title" class="intro-reveal rounded-[22px] border border-white bg-white/85 p-5 shadow-soft">
            <div class="flex items-center justify-between">
              <span class="flex h-10 w-10 items-center justify-center rounded-xl bg-brand/10 text-brand"><component :is="step.icon" :size="18" /></span>
              <span class="text-[12px] font-semibold text-muted">0{{ index + 1 }}</span>
            </div>
            <h3 class="mt-4 text-[16px] font-semibold">{{ step.title }}</h3>
            <p class="mt-1 text-[12px] text-muted">{{ step.desc }}</p>
          </div>
        </div>
      </section>

      <section class="mx-auto max-w-[1180px] px-5 pb-20">
        <div class="intro-reveal rounded-[28px] bg-gradient-to-r from-brand via-brand-light to-brand-teal px-8 py-12 text-center text-white shadow-glow">
          <h2 class="text-[30px] font-semibold">下一次复盘，就从一次对话开始</h2>
          <p class="mt-3 text-[14px] text-white/85">把经历留下来，把变化看清楚，把下一步带走。</p>
          <button type="button" class="intro-ripple-host mt-7 inline-flex items-center gap-2 overflow-hidden rounded-full bg-white px-6 py-3 text-[14px] font-semibold text-brand transition-transform hover:-translate-y-0.5" @click="onCta">
            {{ ctaLabel }} <ArrowRight :size="16" />
          </button>
        </div>
      </section>
    </main>
    <footer class="border-t border-line bg-white/70 py-6 text-center text-[12px] text-muted">
      Cairn · 记录留在这里，随时回来对照自己走过的一段路
    </footer>
  </div>
</template>
