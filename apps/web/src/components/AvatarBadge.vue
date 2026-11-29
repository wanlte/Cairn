<script setup lang="ts">
import { computed, type Component } from 'vue'
import { Activity, Heart, Sparkles, Star, Sun, Zap } from 'lucide-vue-next'

const props = withDefaults(
  defineProps<{
    preset?: string
    color?: string
    name?: string
    size?: number
  }>(),
  { preset: 'spark', color: '#4F46E5', name: '我', size: 36 },
)

const icons: Record<string, Component> = {
  spark: Sparkles,
  star: Star,
  heart: Heart,
  zap: Zap,
  sun: Sun,
  pulse: Activity,
}

const icon = computed(() => icons[props.preset] || Sparkles)
const style = computed(() => ({
  width: `${props.size}px`,
  height: `${props.size}px`,
  background: `linear-gradient(135deg, ${props.color}, #6D5DF6)`,
}))
</script>

<template>
  <span
    class="inline-flex shrink-0 items-center justify-center rounded-full border border-white/70 text-white shadow-sm"
    :style="style"
    :title="name"
  >
    <component :is="icon" :size="Math.round(size * 0.5)" />
  </span>
</template>
