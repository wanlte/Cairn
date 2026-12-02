<script setup lang="ts">
import { ArrowRight, CheckCircle2 } from 'lucide-vue-next'

defineProps<{ ctaLabel: string }>()
const emit = defineEmits<{ cta: [] }>()

const highlights = ['五段式复盘', '成长画像', '证据可追溯', '本地知识库', '离线分享']
</script>

<template>
  <section class="relative mx-auto flex max-w-[1180px] flex-col gap-12 px-5 pb-20 pt-16 lg:flex-row lg:items-center lg:gap-16 lg:pt-20">
    <div class="intro-hero-glow" aria-hidden="true"></div>

    <div class="relative z-10 flex-1">
      <p class="intro-eyebrow" data-reveal>个人成长档案 · Personal Archive</p>
      <h1 class="intro-hero-title" data-reveal data-reveal-index="1">
        把散落的对话与文件，<br />
        变成<span class="intro-accent-word">看得见的成长故事</span>
      </h1>
      <p class="intro-hero-lede" data-reveal data-reveal-index="2">
        导入对话，或接入本地文件夹。Cairn 帮你整理成能检索、能追问、能回看证据的复盘报告与知识库。不是冷冰冰的评分，而是让你一眼看懂这段时间的自己。
      </p>

      <div class="mt-9 flex flex-wrap items-center gap-3" data-reveal data-reveal-index="3">
        <button type="button" class="intro-cta-primary" @click="emit('cta')">
          {{ ctaLabel }} <ArrowRight :size="16" />
        </button>
        <a href="#journey" class="intro-cta-ghost">看看怎么运作</a>
      </div>

      <div class="mt-12 flex flex-wrap gap-x-8 gap-y-3 border-t border-[color:var(--line)] pt-5" data-reveal data-reveal-index="4">
        <span v-for="tag in highlights" :key="tag" class="flex items-center gap-2 text-[12px] text-[color:var(--muted)]">
          <span class="h-1 w-1 rounded-full bg-[color:var(--accent-2)]"></span>
          {{ tag }}
        </span>
      </div>
    </div>

    <aside class="intro-card relative z-10 w-full max-w-[360px] shrink-0 p-6" data-reveal data-reveal-index="2">
      <div class="flex items-center justify-between">
        <span class="intro-card-index">NO.01</span>
        <span class="text-[12px] text-[color:var(--muted)]">本周成长故事 · 互动版</span>
      </div>
      <h2 class="intro-serif mt-5 text-[22px] font-semibold leading-snug">从急着下结论，<br />到先补上验证</h2>
      <div class="mt-6 space-y-4">
        <div class="border-t border-[color:var(--line)] pt-4">
          <p class="text-[11px] tracking-wider text-[color:var(--faint)]">发生了什么</p>
          <p class="mt-1.5 text-[13px] leading-relaxed text-[color:var(--ink)]">三次讨论都围绕同一个上线判断</p>
        </div>
        <div class="border-t border-[color:var(--line)] pt-4">
          <p class="text-[11px] tracking-wider text-[color:var(--faint)]">想法的变化</p>
          <p class="mt-1.5 text-[13px] leading-relaxed text-[color:var(--ink)]">先验证，再决定</p>
        </div>
      </div>
      <div class="mt-6 flex items-center gap-2 border-t border-[color:var(--line)] pt-4 text-[12px] text-[color:var(--accent)]">
        <CheckCircle2 :size="14" /> 证据都在，结论可回看
      </div>
    </aside>
  </section>
</template>
