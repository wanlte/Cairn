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
import IntroGlassCube from '../components/intro/IntroGlassCube.vue'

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
  <div ref="root" class="intro min-h-screen bg-canvas text-ink">
    <header class="fixed inset-x-0 top-0 z-50 h-[68px] border-b border-white/70 bg-white/80 backdrop-blur-xl">
      <div class="mx-auto flex h-full max-w-[1180px] items-center justify-between px-5">
        <button type="button" class="vt-brand ui-focus-ring flex items-center gap-2.5 tactile" @click="onCta">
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
        <button type="button" class="tactile ui-focus-ring inline-flex items-center gap-1.5 rounded-full bg-brand px-4 py-2 text-[13px] font-semibold text-white shadow-glow" @click="onCta">
          {{ ctaLabel }} <ArrowRight :size="14" />
        </button>
      </div>
    </header>

    <main class="pt-[68px]">
      <IntroHero :cta-label="ctaLabel" @cta="onCta" />

      <section id="features" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="eyebrow">CORE CAPABILITIES</p>
        <h2 class="text-[30px] font-semibold">从记录到成长，一条线走完</h2>
        <p class="mt-2 text-[14px] text-muted">每个能力都围绕一件事：让你的复盘能读懂、能追问、能带走。</p>
        <IntroCapabilityCarousel :features="introFeatures" />
      </section>

      <section id="numbers" class="mx-auto max-w-[1180px] px-5 py-16">
        <IntroMetrics :metrics="introMetrics" />
      </section>

      <section id="journey" class="mx-auto max-w-[1180px] px-5 py-16">
        <p class="eyebrow">HOW IT WORKS</p>
        <h2 class="text-[30px] font-semibold">六步，把对话与文件变成故事</h2>
        <div class="mt-8 grid items-start gap-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.9fr)] lg:gap-14">
          <IntroJourneyTimeline :journey="introJourney" />
          <div class="lg:sticky lg:top-24">
            <IntroGlassCube />
          </div>
        </div>
      </section>

      <section class="mx-auto max-w-[1180px] px-5 pb-20">
        <div class="rounded-[28px] bg-gradient-to-r from-brand via-brand-light to-brand-teal px-8 py-12 text-center text-white shadow-glow">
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
