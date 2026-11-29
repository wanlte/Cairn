<script setup lang="ts">
import { computed } from 'vue'
import { Activity, LoaderCircle, Timer } from 'lucide-vue-next'
import { workspace } from '../stores/workspace'

const usage = computed(() => workspace.state.chatUsage)
const seconds = computed(() => (workspace.state.chatElapsedMs / 1000).toFixed(1))
const tokenText = computed(() => {
  const value = usage.value
  if (!value) return '等待本次调用统计'
  return `${value.total_tokens} tokens（输入 ${value.prompt_tokens} / 输出 ${value.completion_tokens}）`
})
const costText = computed(() => {
  const value = usage.value
  if (!value) return '—'
  return `¥${value.cost_cny.toFixed(4)}`
})
</script>

<template>
  <div class="rounded-[18px] border border-brand/15 bg-gradient-to-br from-white to-[#f2f4ff] p-4 shadow-sm">
    <div class="flex items-center gap-3">
      <span class="flex h-9 w-9 items-center justify-center rounded-full bg-brand/10 text-brand">
        <LoaderCircle :size="18" class="animate-spin" />
      </span>
      <div class="min-w-0 flex-1">
        <p class="text-[13px] font-semibold text-ink">{{ workspace.state.chatStep || '正在准备' }}</p>
        <p class="mt-0.5 truncate text-[11px] text-muted">正在连接模型服务，回答会逐字出现在这里</p>
      </div>
      <span class="flex items-center gap-1 rounded-full bg-white px-2.5 py-1 text-[11px] font-semibold text-brand">
        <Timer :size="12" /> {{ seconds }} 秒
      </span>
    </div>
    <div class="mt-3 grid grid-cols-2 gap-2 border-t border-[#eef0f6] pt-3 text-[11px] sm:grid-cols-4">
      <div>
        <p class="text-muted">模型调用</p>
        <p class="mt-0.5 font-semibold text-ink">{{ usage?.calls ?? 0 }} 次</p>
      </div>
      <div class="col-span-2">
        <p class="text-muted">本次 token</p>
        <p class="mt-0.5 truncate font-semibold text-ink">{{ tokenText }}</p>
      </div>
      <div>
        <p class="text-muted">预计成本</p>
        <p class="mt-0.5 font-semibold text-ink">{{ costText }}</p>
      </div>
    </div>
    <p class="mt-2 flex items-center gap-1.5 text-[10px] text-[#9aa2b4]">
      <Activity :size="11" /> 统计来自本次模型调用记录，不会使用或展示你的密钥。
    </p>
  </div>
</template>
