<script setup lang="ts">
import { ref } from 'vue'
import { FolderPlus, Play, FolderOpen } from 'lucide-vue-next'
import type { KnowledgeSource } from '../../api/knowledge'
import KnowledgeDirectoryPicker from './KnowledgeDirectoryPicker.vue'

defineProps<{ sources: KnowledgeSource[]; busy: boolean }>()
const emit = defineEmits<{
  add: [rootPath: string, isEnabled: boolean]
  scan: [source: KnowledgeSource]
  select: [source: KnowledgeSource]
}>()

const showAdd = ref(false)
const pickerOpen = ref(false)
const rootPath = ref('')
const isEnabled = ref(true)

function onDirectorySelected(path: string): void {
  rootPath.value = path
  isEnabled.value = true
  showAdd.value = true
  pickerOpen.value = false
}

function submit(): void {
  if (!rootPath.value.trim()) return
  emit('add', rootPath.value.trim(), isEnabled.value)
  rootPath.value = ''
  isEnabled.value = true
  showAdd.value = false
}
</script>

<template>
  <section class="card animate-fade-up">
    <div class="card-head">
      <div>
        <h2 class="text-[16px] font-semibold text-ink">本地来源</h2>
        <p class="mt-1 text-[12px] text-muted">选择服务端可读取的文件夹</p>
      </div>
      <button type="button" class="btn ghost small" @click="pickerOpen = true">
        <FolderPlus :size="14" class="mr-1 inline" />添加
      </button>
    </div>

    <div v-if="showAdd" class="mt-4 rounded-[14px] border border-[#eef0f6] bg-[#f8fafc] p-4">
      <label class="block text-[12px] text-muted">
        目录绝对路径
        <input
          v-model="rootPath"
          class="mt-2 w-full rounded-xl border border-[#e4e8f0] bg-white px-3.5 py-2.5 font-mono text-[13px] text-ink outline-none focus:border-brand/50"
          placeholder="例如 D:/notes 或 /home/user/notes"
        />
      </label>
      <label class="mt-3 flex items-center gap-2 text-[13px] text-ink">
        <input v-model="isEnabled" type="checkbox" class="h-4 w-4 accent-brand" />启用此来源
      </label>
      <button type="button" class="btn small mt-4 w-full" :disabled="busy || !rootPath.trim()" @click="submit">
        保存并开始使用
      </button>
    </div>

    <div v-if="!sources.length && !showAdd" class="mt-4 rounded-[14px] border border-dashed border-[#e4e8f0] py-8 text-center">
      <p class="text-[13px] text-muted">还没有配置本地来源</p>
      <p class="mt-1 text-[12px] text-muted">添加一个文件夹，开始建立你的知识库</p>
      <button type="button" class="mt-2 text-[12px] font-medium text-brand hover:underline" @click="showAdd = true">
        手动输入路径
      </button>
    </div>

    <ul v-else class="mt-4 space-y-2">
      <li
        v-for="source in sources"
        :key="source.id"
        class="hover-reveal ui-focus-ring group cursor-pointer rounded-[14px] border border-[#eef0f6] bg-white p-3.5 transition-all hover:border-brand/30 hover:shadow-soft"
        tabindex="0"
        data-ripple
        @click="emit('select', source)"
        @keydown.enter="emit('select', source)"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0 flex-1">
            <p class="flex items-center gap-1.5 truncate font-mono text-[12.5px] font-medium text-ink">
              <FolderOpen :size="14" class="shrink-0 text-brand" />{{ source.root_path }}
            </p>
            <p class="mt-1.5 text-[11px] text-muted">
              {{ source.file_count }} 个文件 · {{ source.chunk_count }} 个片段
              <span v-if="source.last_scan_at"> · {{ new Date(source.last_scan_at).toLocaleString() }}</span>
            </p>
          </div>
          <button
            type="button"
            class="tactile ui-focus-ring flex shrink-0 items-center gap-1 rounded-lg border border-[#e4e8f0] px-2.5 py-1.5 text-[12px] font-medium text-brand transition-colors hover:border-brand/40"
            :disabled="busy || !source.is_enabled"
            @click.stop="emit('scan', source)"
          >
            <Play :size="13" />扫描
          </button>
        </div>
      </li>
    </ul>

    <KnowledgeDirectoryPicker :open="pickerOpen" @close="pickerOpen = false" @select="onDirectorySelected" />
  </section>
</template>
