<script setup lang="ts">
import { computed, ref } from 'vue'
import { ArrowRight, Sparkles } from 'lucide-vue-next'
import { auth } from '../stores/auth'
import { usePointerCapabilities } from '../composables/usePointerCapabilities'
import { useViewTransition } from '../composables/useViewTransition'
import { useReveal } from '../composables/useReveal'
import { introFeatures, introJourney, introMetrics } from '../data/intro'
import IntroHero from '../components/intro/IntroHero.vue'
import IntroCapabilityCarousel from '../components/intro/IntroCapabilityCarousel.vue'
import IntroMetrics from '../components/intro/IntroMetrics.vue'
import IntroJourneyTimeline from '../components/intro/IntroJourneyTimeline.vue'

const root = ref<HTMLElement | null>(null)
const { reducedMotion } = usePointerCapabilities()
const { navigate } = useViewTransition()
useReveal(root, { reducedMotion: reducedMotion.value })

const ctaLabel = computed(() => (auth.isLoggedIn.value ? '回到对话' : '免费开始'))
const ctaTarget = computed(() => (auth.isLoggedIn.value ? 'home' : 'login'))

function onCta(): void {
  navigate({ name: ctaTarget.value })
}
</script>

<template>
  <div ref="root" class="intro">
    <header class="intro-header fixed inset-x-0 top-0 z-50 h-[64px]">
      <div class="mx-auto flex h-full max-w-[1180px] items-center justify-between px-5">
        <button type="button" class="vt-brand ui-focus-ring tactile flex items-center gap-2.5" @click="onCta">
          <span class="flex h-9 w-9 items-center justify-center bg-[color:var(--ink)] text-[color:var(--paper-2)]">
            <Sparkles :size="18" />
          </span>
          <span class="intro-serif text-[17px] font-semibold tracking-tight">Cairn</span>
        </button>
        <nav class="hidden items-center gap-7 md:flex">
          <a href="#features" class="intro-nav-link">产品能力</a>
          <a href="#numbers" class="intro-nav-link">数字亮点</a>
          <a href="#journey" class="intro-nav-link">体验路径</a>
        </nav>
        <button type="button" class="intro-cta-primary !px-4 !py-2 text-[13px]" @click="onCta">
          {{ ctaLabel }} <ArrowRight :size="14" />
        </button>
      </div>
    </header>

    <main class="pt-[64px]">
      <IntroHero :cta-label="ctaLabel" @cta="onCta" />

      <section id="features" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="intro-eyebrow" data-reveal>核心能力 · Core Capabilities</p>
        <h2 class="intro-section-title" data-reveal data-reveal-index="1">从记录到成长，一条线走完</h2>
        <p class="intro-section-lead" data-reveal data-reveal-index="2">每个能力都围绕一件事：让你的复盘能读懂、能追问、能带走。</p>
        <IntroCapabilityCarousel :features="introFeatures" />
      </section>

      <section id="numbers" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="intro-eyebrow" data-reveal>数字亮点 · Numbers</p>
        <h2 class="intro-section-title" data-reveal data-reveal-index="1">一些看得见的刻度</h2>
        <p class="intro-section-lead" data-reveal data-reveal-index="2">数字只反映产品已经完成的迭代与结构，而非商业规模。</p>
        <div class="mt-8">
          <IntroMetrics :metrics="introMetrics" />
        </div>
      </section>

      <section id="journey" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="intro-eyebrow" data-reveal>体验路径 · How It Works</p>
        <h2 class="intro-section-title" data-reveal data-reveal-index="1">六步，把对话与文件变成故事</h2>
        <IntroJourneyTimeline :journey="introJourney" />
      </section>

      <section class="mx-auto max-w-[1180px] px-5 pb-20">
        <div class="intro-card flex flex-col items-start gap-6 p-8 sm:flex-row sm:items-center sm:justify-between sm:p-10" data-reveal>
          <div>
            <h2 class="intro-section-title !text-[28px]">下一次复盘，就从一次对话开始</h2>
            <p class="mt-2 text-[14px] text-[color:var(--muted)]">把经历留下来，把变化看清楚，把下一步带走。</p>
          </div>
          <button type="button" class="intro-cta-primary shrink-0" @click="onCta">
            {{ ctaLabel }} <ArrowRight :size="16" />
          </button>
        </div>
      </section>
    </main>

    <footer class="border-t border-[color:var(--line)] py-6 text-center text-[12px] text-[color:var(--faint)]">
      Cairn · 记录留在这里，随时回来对照自己走过的一段路
    </footer>
  </div>
</template>
