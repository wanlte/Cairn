<script setup lang="ts">
import { ref } from 'vue'
import { FileText, LoaderCircle, Search, Sparkles } from 'lucide-vue-next'
import { knowledgeApi, type KnowledgeAskResult, type KnowledgeSearchResult } from '../../api/knowledge'
import { friendlyError } from '../../utils/friendly'

const query = ref('')
const searchResult = ref<KnowledgeSearchResult | null>(null)
const askResult = ref<KnowledgeAskResult | null>(null)
const searching = ref(false)
const asking = ref(false)
const error = ref('')

function fileName(path: string): string {
  return path.split(/[\\/]/).pop() || path
}

async function runSearch(): Promise<void> {
  if (!query.value.trim() || searching.value) return
  searching.value = true
  error.value = ''
  askResult.value = null
  try {
    searchResult.value = await knowledgeApi.search(query.value.trim(), 6)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    searching.value = false
  }
}

async function runAsk(): Promise<void> {
  if (!query.value.trim() || asking.value) return
  asking.value = true
  error.value = ''
  searchResult.value = null
  try {
    askResult.value = await knowledgeApi.ask(query.value.trim(), 6)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    asking.value = false
  }
}
</script>

<template>
  <div class="space-y-3">
    <p class="text-[11px] font-semibold uppercase tracking-[0.1em] text-muted">快速查知识库</p>
    <div class="flex gap-1.5">
      <input
        v-model="query"
        class="min-w-0 flex-1 rounded-[11px] border border-[#e4e8f0] bg-white px-3 py-2 text-[12px] text-ink outline-none placeholder:text-[#b5bdcf] focus:border-brand/50"
        placeholder="搜索你的资料…"
        @keyup.enter="runSearch"
      />
      <button type="button" class="btn small shrink-0" :disabled="searching || !query.trim()" @click="runSearch">
        <Search v-if="!searching" :size="13" />
        <LoaderCircle v-else :size="13" class="animate-spin" />
      </button>
      <button type="button" class="btn ghost small shrink-0" :disabled="asking || !query.trim()" @click="runAsk">
        <Sparkles v-if="!asking" :size="13" />
        <LoaderCircle v-else :size="13" class="animate-spin" />
      </button>
    </div>

    <p v-if="error" class="rounded-lg border border-red-100 bg-red-50 px-3 py-1.5 text-[11px] text-[#b42318]">{{ error }}</p>

    <div v-if="askResult" class="rounded-[11px] border border-[#eef0f6] bg-white p-3">
      <p class="whitespace-pre-wrap text-[12.5px] leading-[1.7] text-ink">{{ askResult.answer }}</p>
      <div v-if="askResult.sources.length" class="mt-2 border-t border-[#eef0f6] pt-2">
        <p class="text-[10px] text-muted">来源：</p>
        <p v-for="s in askResult.sources.slice(0, 3)" :key="s.chunk_id" class="truncate font-mono text-[10px] text-[#8b93a7]">{{ fileName(s.rel_path) }}</p>
      </div>
    </div>

    <div v-if="searchResult" class="space-y-2">
      <p v-if="!searchResult.items.length" class="rounded-[11px] border border-dashed border-[#e4e8f0] py-4 text-center text-[11px] text-muted">没有找到相关内容</p>
      <article
        v-for="item in searchResult.items.slice(0, 4)"
        :key="item.chunk_id"
        class="rounded-[12px] border border-[#eef0f6] bg-white p-2.5 transition-all hover:border-brand/30"
      >
        <div class="flex items-center gap-2">
          <FileText :size="12" class="shrink-0 text-brand" />
          <p class="truncate text-[11.5px] font-medium text-ink">{{ fileName(item.rel_path) }}</p>
        </div>
        <p class="mt-1 line-clamp-2 text-[11px] leading-[1.5] text-[#5b6478]">{{ item.snippet }}</p>
      </article>
    </div>

    <p v-if="!searchResult && !askResult && !error" class="rounded-[11px] border border-dashed border-[#e4e8f0] py-3 text-center text-[10.5px] text-muted">
      在对话界面也能查你的资料库
    </p>
  </div>
</template>
