<script setup lang="ts">
import { ShieldCheck } from 'lucide-vue-next'

defineProps<{ eyebrow: string; title: string; description: string }>()
</script>

<template>
  <div class="workbench relative min-h-screen overflow-hidden bg-[#0B1020] text-[#E8EEF7]">
    <div class="pointer-events-none absolute -left-32 -top-40 h-[420px] w-[420px] rounded-full bg-[#3DD6C3]/10 blur-[100px]" />
    <div class="pointer-events-none absolute -right-32 top-10 h-[460px] w-[460px] rounded-full bg-[#6C7CFF]/12 blur-[110px]" />
    <div class="workbench-grid pointer-events-none absolute inset-0 opacity-30" />
    <div class="relative mx-auto max-w-[1360px] px-5 py-10 sm:px-8">
      <header class="mb-8 flex flex-wrap items-end justify-between gap-5">
        <div>
          <p class="mb-2 text-[11px] font-semibold tracking-[.18em] text-[#3DD6C3]">{{ eyebrow }}</p>
          <h1 class="text-[28px] font-bold tracking-tight">{{ title }}</h1>
          <p class="mt-2 max-w-2xl text-sm leading-6 text-[#9BACC7]">{{ description }}</p>
        </div>
        <div class="flex items-center gap-2 rounded-full border border-[#3DD6C3]/20 bg-[#3DD6C3]/8 px-3.5 py-2 text-xs text-[#8DE9DD]">
          <ShieldCheck :size="14" /> 本地读取 · 默认脱敏
        </div>
      </header>
      <slot />
    </div>
  </div>
</template>
