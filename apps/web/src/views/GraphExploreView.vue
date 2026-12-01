<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { LoaderCircle, Network, RefreshCw, Users } from 'lucide-vue-next'
import { insightsApi } from '../api/client'
import type { RelationGraph } from '../types'
import { friendlyError } from '../utils/friendly'
import WorkbenchShell from '../components/WorkbenchShell.vue'
import InteractiveGraph from '../components/InteractiveGraph.vue'
import EvidenceDrawer from '../components/EvidenceDrawer.vue'

const graph = ref<RelationGraph>({ nodes: [], edges: [] })
const selected = ref<{ id: string; kind: string; label: string } | null>(null)
const kind = ref('all')
const minWeight = ref(0)
const loading = ref(false)
const error = ref('')
const filtered = computed(() => ({ nodes: graph.value.nodes.filter((n) => (kind.value === 'all' || n.kind === kind.value) && n.weight >= minWeight.value), edges: graph.value.edges }))

async function load(): Promise<void> {
  loading.value = true
  error.value = ''
  try { graph.value = await insightsApi.graph() } catch (err) { error.value = friendlyError(err) } finally { loading.value = false }
}
async function rebuild(): Promise<void> {
  loading.value = true
  try { await insightsApi.rebuildGraph(); await load() } catch (err) { error.value = friendlyError(err) } finally { loading.value = false }
}
onMounted(load)
</script>

<template>
  <WorkbenchShell eyebrow="KNOWLEDGE GRAPH" title="图谱探索" description="每个节点都不是孤立的结论。点开它，沿着证据回到最初的对话与复盘。">
    <p v-if="error" class="mb-4 rounded-xl border border-[#FF6B6B]/25 bg-[#FF6B6B]/8 px-4 py-3 text-sm text-[#FFAAAA]">{{ error }}</p>
    <div class="mb-4 flex flex-wrap items-center gap-3 rounded-2xl border border-white/10 bg-[#111A2E]/70 p-3">
      <div class="flex rounded-xl bg-black/20 p-1 text-xs"><button class="rounded-lg px-3 py-2" :class="kind === 'all' ? 'bg-[#3DD6C3]/12 text-[#3DD6C3]' : 'text-[#7386A3]'" @click="kind = 'all'">全部</button><button class="flex items-center gap-1.5 rounded-lg px-3 py-2" :class="kind === 'topic' ? 'bg-[#6C7CFF]/15 text-[#9BA8FF]' : 'text-[#7386A3]'" @click="kind = 'topic'"><Network :size="12" />话题</button><button class="flex items-center gap-1.5 rounded-lg px-3 py-2" :class="kind === 'person' ? 'bg-[#3DD6C3]/12 text-[#3DD6C3]' : 'text-[#7386A3]'" @click="kind = 'person'"><Users :size="12" />人物</button></div>
      <label class="flex items-center gap-2 text-xs text-[#9BACC7]">最小权重<input v-model.number="minWeight" type="number" min="0" class="workbench-input w-20 px-3 py-2" /></label>
      <span class="text-[11px] text-[#7386A3]">显示 {{ filtered.nodes.length }} / {{ graph.nodes.length }} 个节点</span>
      <button class="ml-auto flex items-center gap-2 rounded-xl border border-white/10 px-3 py-2 text-xs text-[#9BACC7] hover:border-[#3DD6C3]/30 hover:text-white" :disabled="loading" @click="rebuild"><LoaderCircle v-if="loading" :size="13" class="animate-spin" /><RefreshCw v-else :size="13" />重建图谱</button>
    </div>
    <div class="overflow-hidden rounded-2xl border border-white/10 bg-[#111A2E]/60 lg:flex">
      <div class="min-w-0 flex-1"><InteractiveGraph :graph="filtered" @select="selected = $event" /></div>
      <EvidenceDrawer v-if="selected" :node="selected" @close="selected = null" />
    </div>
  </WorkbenchShell>
</template>
