<script setup lang="ts">
import type { IntroJourneyStep } from '../../data/intro'

defineProps<{ journey: IntroJourneyStep[] }>()
</script>

<template>
  <ol class="intro-timeline mt-8">
    <li
      v-for="(step, index) in journey"
      :key="step.title"
      class="intro-timeline-step"
      :class="{ 'is-current': index === 0 }"
      data-reveal
      :data-reveal-index="index"
    >
      <div class="flex items-center gap-3">
        <span class="flex h-10 w-10 items-center justify-center rounded-xl bg-brand/10 text-brand"><component :is="step.icon" :size="18" /></span>
        <h3 class="text-[16px] font-semibold text-ink">{{ step.title }}</h3>
      </div>
      <p class="mt-1 text-[12px] text-muted">{{ step.desc }}</p>
      <p class="mt-2 text-[13px] leading-relaxed text-[#5b6478]">{{ step.detail }}</p>
    </li>
  </ol>
</template>
