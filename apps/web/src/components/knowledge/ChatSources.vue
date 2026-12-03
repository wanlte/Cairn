<script setup lang="ts">
import { BookOpen, FileText } from 'lucide-vue-next'
import type { ChatKnowledgeGrounding } from '../../types'

const props = defineProps<{ grounding: ChatKnowledgeGrounding }>()

function fileName(path: string): string {
  return path.split(/[\\/]/).pop() || path
}
</script>

<template>
  <div v-if="props.grounding.items.length" class="mt-3 border-t border-[#eef0f6] pt-2.5">
    <div class="flex items-center justify-between gap-2">
      <p class="flex items-center gap-1.5 text-[11px] font-semibold text-[#667085]">
        <BookOpen :size="12" class="text-brand" />引用来源
      </p>
      <span class="rounded-full bg-[#eef0ff] px-2 py-0.5 text-[10px] font-medium text-brand">
        {{ props.grounding.triggered_by === 'manual' ? '指定知识库' : '智能引用' }}
      </span>
    </div>
    <ul class="mt-2 space-y-1.5">
      <li
        v-for="item in props.grounding.items.slice(0, 3)"
        :key="item.chunk_id"
        class="flex items-start gap-2 rounded-[11px] border border-[#f0f2f7] bg-[#fafbff] px-2.5 py-2"
      >
        <span class="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-[8px] bg-white text-brand shadow-sm">
          <FileText :size="13" />
        </span>
        <div class="min-w-0 flex-1">
          <div class="flex items-center justify-between gap-2">
            <p class="truncate text-[12px] font-medium text-[#172033]" :title="item.rel_path">
              {{ fileName(item.rel_path) }}
            </p>
            <span class="shrink-0 rounded-full bg-[#e8f8f4] px-1.5 py-0.5 text-[9px] font-semibold uppercase text-[#0f766e]">
              {{ item.file_type }}
            </span>
          </div>
          <p class="mt-0.5 truncate font-mono text-[10px] text-[#98a2b3]" :title="item.rel_path">{{ item.rel_path }}</p>
          <p class="mt-1 line-clamp-2 text-[11px] leading-[1.55] text-[#667085]">{{ item.snippet }}</p>
        </div>
      </li>
    </ul>
  </div>
</template>
