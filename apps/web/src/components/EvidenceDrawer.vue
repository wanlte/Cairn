<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import { ArrowUpRight, FileText, LoaderCircle, X } from 'lucide-vue-next'
import { graphApi, type NodeEvidence } from '../api/workspaces'
import { friendlyError } from '../utils/friendly'

const props = defineProps<{ node: { id: string; kind: string; label: string } | null }>()
const emit = defineEmits<{ close: [] }>()
const data = ref<NodeEvidence | null>(null)
const error = ref('')
const loading = ref(false)
let request = 0

watch(() => props.node, async (node) => {
  const current = ++request
  data.value = null
  error.value = ''
  if (!node) return
  loading.value = true
  try {
    const result = await graphApi.evidence(node.id, node.kind)
    if (current === request) data.value = result
  } catch (err) { if (current === request) error.value = friendlyError(err) } finally { if (current === request) loading.value = false }
}, { immediate: true })
onBeforeUnmount(() => { request += 1 })
</script>

<template>
  <aside v-if="node" class="flex h-full w-full flex-col border-l border-white/10 bg-[#0B1020] md:w-[390px]">
    <header class="flex items-start justify-between border-b border-white/8 p-5">
      <div><p class="text-[10px] tracking-widest text-[#3DD6C3]">{{ node.kind === 'person' ? 'PERSON' : 'TOPIC' }}</p><h2 class="mt-1 text-lg font-semibold">{{ node.label }}</h2></div>
      <button aria-label="关闭证据" class="rounded-lg p-1 text-[#9BACC7] hover:bg-white/5 hover:text-white" @click="emit('close')"><X :size="18" /></button>
    </header>
    <div class="flex-1 overflow-y-auto p-5">
      <div v-if="loading" class="flex items-center gap-2 py-10 text-sm text-[#9BACC7]"><LoaderCircle :size="16" class="animate-spin" />正在查找证据…</div>
      <p v-else-if="error" class="rounded-xl bg-[#FF6B6B]/8 p-3 text-sm text-[#FFAAAA]">{{ error }}</p>
      <template v-else-if="data">
        <p class="text-[11px] font-semibold tracking-wider text-[#7386A3]">支撑证据 · {{ data.items.length }}</p>
        <article v-for="item in data.items" :key="item.fragment_id" class="mt-3 rounded-xl border border-white/8 bg-white/[.025] p-4">
          <div class="flex items-center justify-between"><span class="flex items-center gap-1.5 text-[11px] text-[#3DD6C3]"><FileText :size="12" />证据 #{{ item.fragment_id }}</span><time class="text-[10px] text-[#7386A3]">{{ new Date(item.created_at).toLocaleDateString() }}</time></div>
          <pre class="mt-3 whitespace-pre-wrap break-words font-sans text-xs leading-6 text-[#C7D5E7]">{{ JSON.stringify(item.payload, null, 2) }}</pre>
          <p class="mt-3 truncate border-t border-white/5 pt-2 font-mono text-[10px] text-[#7386A3]">{{ item.source_ref }}</p>
        </article>
        <p v-if="!data.items.length" class="py-8 text-sm text-[#7386A3]">暂未找到直接匹配的碎片。可尝试重建图谱。</p>
        <template v-if="data.judgments.length"><p class="mb-3 mt-7 text-[11px] font-semibold tracking-wider text-[#7386A3]">关联复盘判断</p><router-link v-for="item in data.judgments" :key="item.id" :to="`/reports/${item.report_id}`" class="mb-2 flex items-center justify-between rounded-xl border border-[#6C7CFF]/15 bg-[#6C7CFF]/5 p-3 text-xs text-[#B9C2FF] hover:bg-[#6C7CFF]/10"><span>{{ item.section }} · 报告 #{{ item.report_id }}</span><ArrowUpRight :size="14" /></router-link></template>
      </template>
    </div>
  </aside>
</template>
