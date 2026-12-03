<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ArrowUp, BookOpen, Sparkles, X } from 'lucide-vue-next'
import FileDropzone from './FileDropzone.vue'
import DirectionPicker from './DirectionPicker.vue'
import { workspace } from '../stores/workspace'

const input = computed({
  get: () => workspace.state.input,
  set: (value: string) => (workspace.state.input = value),
})
const focused = ref(false)
const props = withDefaults(defineProps<{ compact?: boolean }>(), { compact: false })
const filesReady = computed(() => workspace.state.files.every((file) => file.stage === '已完成'))
const knowledgeMode = computed({
  get: () => workspace.state.knowledgeMode,
  set: (value) => workspace.setKnowledgeMode(value),
})
const knowledgeCollectionId = computed({
  get: () => (workspace.state.knowledgeCollectionId == null ? '' : String(workspace.state.knowledgeCollectionId)),
  set: (value) => workspace.setKnowledgeCollection(value ? Number(value) : null),
})

onMounted(() => void workspace.loadKnowledgeCollections())

function send(): void {
  workspace.send()
}

function onKeydown(event: KeyboardEvent): void {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    send()
  }
}
</script>

<template>
  <div
    class="composer group relative z-50 rounded-[24px] bg-white/90 border transition-all duration-200"
    :class="focused ? 'border-brand/50 shadow-glow' : 'border-white/80 shadow-soft'"
  >
    <div class="border-b border-[#eef0f6] px-5" :class="props.compact ? 'py-2' : 'pb-3 pt-4'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <DirectionPicker />
        <div class="flex items-center gap-1.5 rounded-full border border-[#e8eaf2] bg-[#f8fafc] py-1 pl-2.5 pr-1">
          <BookOpen :size="13" class="shrink-0 text-brand" />
          <select
            v-model="knowledgeMode"
            class="cursor-pointer bg-transparent text-[11px] font-semibold text-[#5b6478] outline-none"
            aria-label="知识库引用模式"
          >
            <option value="off">不引用</option>
            <option value="auto">智能引用</option>
            <option value="on">指定知识库</option>
          </select>
          <template v-if="knowledgeMode !== 'off'">
            <span class="h-3 w-px bg-[#dfe3ed]" />
            <select
              v-model="knowledgeCollectionId"
              class="max-w-[120px] cursor-pointer bg-transparent text-[11px] font-medium text-brand outline-none"
              aria-label="选择命名知识库"
            >
              <option value="">默认知识库</option>
              <option v-for="collection in workspace.state.knowledgeCollections" :key="collection.id" :value="String(collection.id)">
                {{ collection.name }}
              </option>
            </select>
          </template>
        </div>
      </div>
    </div>
    <div v-if="workspace.selectedPrompts.value.length" class="flex flex-wrap items-center gap-1.5 px-5 pt-3 animate-fade-up">
      <span class="text-[10px] text-[#a3abbb]">已带提示词</span>
      <span
        v-for="prompt in workspace.selectedPrompts.value"
        :key="prompt.id"
        class="inline-flex items-center gap-1 rounded-full bg-brand/5 px-2.5 py-1 text-[11px] font-semibold text-brand"
        :title="prompt.text"
      >
        {{ prompt.label }}
        <button
          type="button"
          class="flex h-3.5 w-3.5 items-center justify-center rounded-full hover:bg-brand/10"
          :aria-label="`移除 ${prompt.label}`"
          @click="workspace.togglePrompt(prompt.id)"
        >
          <X :size="10" />
        </button>
      </span>
    </div>
    <div class="flex items-start gap-3 px-5" :class="props.compact ? 'pt-2' : 'pt-3'">
      <div class="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand to-brand-teal text-white" :class="props.compact ? 'mt-1' : 'mt-1.5'">
        <Sparkles :size="16" />
      </div>
      <textarea
        v-model="input"
        :rows="props.compact ? 1 : 2"
        class="max-h-48 w-full resize-none border-0 bg-transparent py-1.5 text-[15px] leading-relaxed text-ink outline-none placeholder:text-[#9aa2b4] focus:outline-none focus:ring-0"
        :class="props.compact ? 'min-h-[38px]' : 'min-h-[56px]'"
        placeholder="说说你想整理什么，比如「帮我复盘这一周」"
        @focus="focused = true"
        @blur="focused = false"
        @keydown="onKeydown"
      />
    </div>
    <div class="flex items-center justify-between px-4 pt-1" :class="props.compact ? 'pb-2' : 'pb-3'">
      <div class="flex items-center gap-3 pl-1">
        <FileDropzone />
        <span class="text-[12px] text-[#9aa2b4]">回车发送 · Shift 换行</span>
      </div>
      <button
        type="button"
        class="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-brand to-brand-light text-white shadow-glow transition-all duration-200 hover:scale-105 active:scale-95 disabled:cursor-not-allowed disabled:opacity-40"
        :disabled="workspace.state.busy || !filesReady || (!input.trim() && workspace.state.files.length === 0)"
        aria-label="发送"
        @click="send"
      >
        <ArrowUp :size="18" />
      </button>
    </div>
  </div>
</template>
