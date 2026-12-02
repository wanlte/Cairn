<script setup lang="ts">
import type { IntroJourneyStep } from '../../data/intro'

defineProps<{ journey: IntroJourneyStep[] }>()
</script>

<template>
  <ol class="intro-timeline mt-10">
    <li
      v-for="(step, index) in journey"
      :key="step.title"
      class="intro-timeline-step"
      :class="{ 'is-current': index === 0 }"
      data-reveal
      :data-reveal-index="index"
    >
      <div class="flex items-center gap-3">
        <span class="intro-timeline-index">{{ step.index }}</span>
        <span class="inline-flex h-8 w-8 items-center justify-center border border-[color:var(--line)] bg-[color:var(--paper-3)] text-[color:var(--accent)]">
          <component :is="step.icon" :size="16" />
        </span>
      </div>
      <h3 class="intro-timeline-title">{{ step.title }}</h3>
      <p class="intro-timeline-desc">{{ step.detail }}</p>
      <p class="intro-timeline-note">{{ step.desc }}</p>
    </li>
  </ol>
</template>
