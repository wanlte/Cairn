<script setup lang="ts">
import { FileText, LoaderCircle } from 'lucide-vue-next'
import type { KnowledgeFile } from '../../api/knowledge'

defineProps<{ files: KnowledgeFile[]; loading: boolean }>()

function statusLabel(status: string): string {
  return (
    ({ indexed: '已索引', failed: '失败', parsing: '解析中' } as Record<string, string>)[status] || status
  )
}
</script>

<template>
  <section class="card animate-fade-up" style="animation-delay: .06s">
    <div class="card-head">
      <div>
        <h2 class="text-[16px] font-semibold text-ink">文件</h2>
        <p class="mt-1 text-[12px] text-muted">已解析并入库的文件</p>
      </div>
      <LoaderCircle v-if="loading" :size="16" class="animate-spin text-muted" />
    </div>

    <div v-if="!files.length && !loading" class="mt-4 rounded-[14px] border border-dashed border-[#e4e8f0] py-8 text-center">
      <p class="text-[13px] text-muted">还没有文件</p>
      <p class="mt-1 text-[12px] text-muted">配置来源并扫描后，文件会出现在这里</p>
    </div>

    <ul v-else class="mt-4 max-h-[420px] space-y-1.5 overflow-y-auto pr-1">
      <li
        v-for="file in files"
        :key="file.id"
        class="hover-reveal flex items-center gap-2.5 rounded-[12px] border border-transparent px-2.5 py-2 transition-colors hover:border-[#eef0f6] hover:bg-[#f8fafc]"
      >
        <FileText :size="14" class="shrink-0 text-muted" />
        <div class="min-w-0 flex-1">
          <p class="truncate text-[12.5px] text-ink">{{ file.rel_path }}</p>
          <p class="text-[11px] text-muted">{{ file.chunk_count }} 片段 · {{ file.file_type }}</p>
        </div>
        <span
          class="shrink-0 rounded-full px-2 py-0.5 text-[10.5px] font-medium"
          :class="file.status === 'indexed' ? 'bg-[#e6f7f1] text-[#0f766e]' : 'bg-[#fdeaea] text-[#b42318]'"
        >
          {{ statusLabel(file.status) }}
        </span>
      </li>
    </ul>
  </section>
</template>
