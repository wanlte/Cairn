<script setup lang="ts">
import { Archive, ArchiveRestore, Check, Pin, Trash2 } from 'lucide-vue-next'
import type { WorkspaceTaskResponse } from '../api/client'

const props = defineProps<{
  task: WorkspaceTaskResponse
  tidyMode: boolean
  selected: boolean
}>()

const emit = defineEmits<{
  open: [task: WorkspaceTaskResponse]
  toggleSelect: [taskId: string]
  togglePin: [taskId: string]
  toggleArchive: [task: WorkspaceTaskResponse]
  delete: [task: WorkspaceTaskResponse]
}>()

function titleOf(task: WorkspaceTaskResponse): string {
  const text = (task.user_message || '').trim()
  if (!text) return '一次对话'
  return text.length > 24 ? `${text.slice(0, 24)}…` : text
}

function timeOf(value?: string | null): string {
  if (!value) return ''
  const date = new Date(value)
  return `${date.getMonth() + 1}/${date.getDate()} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

function kindOf(task: WorkspaceTaskResponse): string {
  return task.intent === 'free' ? '对话' : task.intent === 'growth' ? '画像' : '复盘'
}

function statusOf(task: WorkspaceTaskResponse): string {
  if (task.archived) return '已归档'
  if (task.stage === 'WAITING_CONFIRM') return '待确认'
  if (task.stage === 'DONE') return '已完成'
  return '进行中'
}

function statusClass(task: WorkspaceTaskResponse): string {
  if (task.archived) return 'bg-[#f1f4f9] text-[#8b93a7]'
  if (task.stage === 'WAITING_CONFIRM') return 'bg-[#fff5e6] text-[#b45309]'
  if (task.stage === 'DONE') return 'bg-[#e7f6f3] text-[#0f766e]'
  return 'bg-[#eef0ff] text-[#4f46e5]'
}
</script>

<template>
  <div
    class="history-item group flex cursor-pointer gap-2.5 rounded-[13px] border border-transparent px-3 py-2.5 transition-all duration-200 hover:border-[#e9ecf5] hover:bg-[#f8fafc]"
    :class="props.selected ? '!border-brand/25 !bg-brand/[.06]' : ''"
    @click="emit('open', props.task)"
  >
    <button
      v-if="props.tidyMode"
      type="button"
      class="mt-0.5 flex h-[18px] w-[18px] shrink-0 items-center justify-center rounded-full border"
      :class="props.selected ? 'border-brand bg-brand text-white' : 'border-[#cfd5e2]'"
      @click.stop="emit('toggleSelect', props.task.task_id)"
    >
      <Check v-if="props.selected" :size="10" />
    </button>

    <div class="min-w-0 flex-1">
      <p class="truncate text-[13px] font-semibold leading-5 text-ink">
        {{ titleOf(props.task) }}
      </p>
      <div class="mt-1 flex flex-wrap items-center gap-1.5 text-[10px] leading-4">
        <span class="shrink-0 tabular-nums text-[#9aa2b4]">{{ timeOf(props.task.created_at) }}</span>
        <span class="shrink-0 rounded-full bg-[#f1f4f9] px-1.5 py-0.5 text-[#7a839a]">
          {{ kindOf(props.task) }}
        </span>
        <span class="shrink-0 rounded-full px-1.5 py-0.5 font-medium" :class="statusClass(props.task)">
          {{ statusOf(props.task) }}
        </span>
        <span v-if="props.task.pinned" class="flex shrink-0 items-center gap-0.5 text-[#b45309]">
          <Pin :size="9" /> 置顶
        </span>
      </div>
    </div>

    <div v-if="!props.tidyMode" class="flex shrink-0 items-center gap-0.5 self-start pt-0.5 opacity-70 transition-opacity group-hover:opacity-100">
      <button
        type="button"
        class="icon-btn small"
        :title="props.task.pinned ? '取消置顶' : '置顶这次对话'"
        @click.stop="emit('togglePin', props.task.task_id)"
      >
        <Pin :size="13" :class="props.task.pinned ? 'text-[#b45309]' : ''" :fill="props.task.pinned ? 'currentColor' : 'none'" />
      </button>
      <button
        type="button"
        class="icon-btn small"
        :title="props.task.archived ? '恢复对话' : '归档对话'"
        @click.stop="emit('toggleArchive', props.task)"
      >
        <ArchiveRestore v-if="props.task.archived" :size="13" />
        <Archive v-else :size="13" />
      </button>
      <button
        type="button"
        class="icon-btn small delete"
        title="删除这条对话"
        @click.stop="emit('delete', props.task)"
      >
        <Trash2 :size="13" />
      </button>
    </div>
  </div>
</template>
