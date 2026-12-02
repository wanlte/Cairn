<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ArrowRight, BarChart3, BookOpen, CheckCircle2, Download, HardDrive, Layers, MessageCircle, Search, Shield, Sparkles, UploadCloud } from 'lucide-vue-next'
import { auth } from '../stores/auth'
import { usePointerCapabilities } from '../composables/usePointerCapabilities'
import { useViewTransition } from '../composables/useViewTransition'

const hero = ref<HTMLElement | null>(null)
const glow = ref<HTMLElement | null>(null)
const root = ref<HTMLElement | null>(null)
const activeMetric = ref(0)
const displayValue = ref(0)
const paused = ref(false)
const { finePointer, reducedMotion } = usePointerCapabilities()
const { navigate } = useViewTransition()

const metrics = [
  { value: 18, label: '产品迭代里程碑', suffix: '个' },
  { value: 5, label: '复盘叙事段落', suffix: '段' },
  { value: 6, label: '系统评测维度', suffix: '维' },
  { value: 5, label: '协作 Agent', suffix: '位' },
  { value: 3, label: '本地文件类型族', suffix: '类' },
]

const features = [
  { icon: UploadCloud, title: '多平台对话导入', desc: 'Markdown、ZIP 与链接正文统一归一化，散落记录一处收拢。' },
  { icon: BookOpen, title: '五段式成长复盘', desc: '从事件、判断到行动项，把一次回看写成能读懂的故事。' },
  { icon: Layers, title: '成长画像与变化', desc: '五组维度增量更新，保留证据来源，也能看出想法怎么变。' },
  { icon: Shield, title: '证据可追溯', desc: '每条结论都回指原始碎片，未验证的部分不会被硬写成结论。' },
  { icon: MessageCircle, title: '对话式追问', desc: '带着具体问题继续聊，回答只从已有记录里找依据。' },
  { icon: Download, title: '可分享互动报告', desc: '导出自带样式和动效的单文件 HTML，离线打开也能看。' },
  { icon: HardDrive, title: '本地知识库', desc: '扫描 Markdown、PDF、Word 与代码文件，增量建立可检索的私人记忆。' },
  { icon: Search, title: '全局检索问答', desc: '关键词与语义混合检索，回答回指来源文件，找得到也读得懂。' },
  { icon: Sparkles, title: '个人洞察', desc: '统计最近关注与主题变化，再用模型写成几句人话。' },
]

const journey = [
  { icon: UploadCloud, title: '交给我', desc: '上传对话或粘贴链接' },
  { icon: HardDrive, title: '接入知识库', desc: '选择文件夹并增量扫描' },
  { icon: BookOpen, title: '生成复盘', desc: '五段式结构自动整理' },
  { icon: Layers, title: '读懂变化', desc: '滚动浏览成长故事' },
  { icon: Search, title: '检索追问', desc: '带着证据继续问下去' },
  { icon: Download, title: '导出分享', desc: '带走一份互动 HTML' },
]

const ctaLabel = computed(() => (auth.isLoggedIn.value ? '回到对话' : '免费开始'))
const ctaTarget = computed(() => (auth.isLoggedIn.value ? 'home' : 'login'))
const currentMetric = computed(() => metrics[activeMetric.value] || metrics[0])

let revealObserver: IntersectionObserver | null = null
let mouseFrame = 0
let countFrame = 0
let carouselTimer = 0
let heroRect: DOMRect | null = null
const point = { x: 0, y: 0 }

function go(name: 'home' | 'login'): void {
  navigate({ name })
}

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

function onCta(): void {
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
  refreshHeroRect()
  window.addEventListener('resize', refreshHeroRect, { passive: true })
  window.addEventListener('scroll', refreshHeroRect, { passive: true })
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
  window.removeEventListener('resize', refreshHeroRect)
  window.removeEventListener('scroll', refreshHeroRect)
  cancelAnimationFrame(mouseFrame)
  cancelAnimationFrame(countFrame)
  window.clearInterval(carouselTimer)
})
</script>

<template>
  <div ref="root" class="min-h-screen bg-canvas text-ink">
    <header class="fixed inset-x-0 top-0 z-50 h-[68px] border-b border-white/70 bg-white/80 backdrop-blur-xl">
      <div class="mx-auto flex h-full max-w-[1180px] items-center justify-between px-5">
        <button type="button" class="vt-brand ui-focus-ring flex items-center gap-2.5 tactile" @click="go(ctaTarget)">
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
        <button type="button" class="tactile ui-focus-ring inline-flex items-center gap-1.5 rounded-full bg-brand px-4 py-2 text-[13px] font-semibold text-white shadow-glow" @click="onCta" @mouseenter="paused = true" @mouseleave="paused = false">
          {{ ctaLabel }} <ArrowRight :size="14" />
        </button>
      </div>
    </header>

    <main class="pt-[68px]">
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
            <button type="button" class="tactile ui-focus-ring inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-brand to-brand-teal px-6 py-3 text-[14px] font-semibold text-white shadow-glow" @click="onCta">
              {{ ctaLabel }} <ArrowRight :size="16" />
            </button>
            <a href="#journey" class="rounded-full border border-line bg-white/80 px-5 py-3 text-[14px] font-semibold text-muted transition-colors hover:border-brand/40 hover:text-brand">看看怎么运作</a>
          </div>
          <div class="mt-10 flex flex-wrap gap-3 text-[12px] text-muted">
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">五段式复盘</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">成长画像</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">证据可追溯</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">本地知识库</span>
            <span class="rounded-full bg-white/80 px-3 py-1.5 shadow-sm">离线分享</span>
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

      <section id="features" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="intro-reveal eyebrow">CORE CAPABILITIES</p>
        <h2 class="intro-reveal text-[30px] font-semibold">从记录到成长，一条线走完</h2>
        <p class="intro-reveal mt-2 text-[14px] text-muted">每个能力都围绕一件事：让你的复盘能读懂、能追问、能带走。</p>
        <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div
            v-for="feature in features"
            :key="feature.title"
            class="ui-focus-ring hover-reveal intro-reveal group rounded-[22px] border border-white bg-white/85 p-6 shadow-soft tactile"
            tabindex="0"
          >
            <span class="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-brand/15 to-brand-teal/15 text-brand transition-transform group-hover:scale-110">
              <component :is="feature.icon" :size="20" />
            </span>
            <h3 class="mt-4 text-[17px] font-semibold">{{ feature.title }}</h3>
            <p class="mt-2 text-[13px] leading-relaxed text-muted">{{ feature.desc }}</p>
            <span class="reveal-on-hover mt-3 inline-flex items-center gap-1 text-[12px] font-semibold text-brand">了解更多 <ArrowRight :size="12" /></span>
          </div>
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
        <h2 class="intro-reveal text-[30px] font-semibold">六步，把对话与文件变成故事</h2>
        <div class="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div v-for="(step, index) in journey" :key="step.title" class="hover-reveal intro-reveal rounded-[22px] border border-white bg-white/85 p-5 shadow-soft tactile">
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
          <button type="button" class="tactile ui-focus-ring mt-7 inline-flex items-center gap-2 rounded-full bg-white px-6 py-3 text-[14px] font-semibold text-brand" @click="onCta">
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
