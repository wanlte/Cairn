<script setup lang="ts">
import { ref } from 'vue'
import { FileText, LoaderCircle, Quote, Search, Sparkles } from 'lucide-vue-next'
import { knowledgeApi, type KnowledgeAskResult, type KnowledgeSearchResult } from '../../api/knowledge'
import { friendlyError } from '../../utils/friendly'

interface SnippetPart {
  text: string
  hit: boolean
}

const query = ref('')
const searchResult = ref<KnowledgeSearchResult | null>(null)
const askResult = ref<KnowledgeAskResult | null>(null)
const searching = ref(false)
const asking = ref(false)
const error = ref('')

function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function fileName(path: string): string {
  return path.split(/[\\/]/).pop() || path
}

function relevanceLabel(index: number): string {
  if (index === 0) return '最佳匹配'
  if (index < 3) return '高度相关'
  return '相关片段'
}

function relevanceClass(index: number): string {
  if (index === 0) return 'bg-brand/10 text-brand'
  if (index < 3) return 'bg-[#e8f8f4] text-[#0f766e]'
  return 'bg-[#f1f3fa] text-muted'
}

function highlightParts(text: string, source: string): SnippetPart[] {
  const terms = [...new Set(
    source
      .trim()
      .split(/[\s,，、;；。！？!?]+/)
      .filter((term) => term.length > 1),
  )]
    .sort((a, b) => b.length - a.length)
    .slice(0, 8)
  if (!terms.length) return [{ text, hit: false }]

  const regex = new RegExp(`(${terms.map(escapeRegExp).join('|')})`, 'gi')
  return text
    .split(regex)
    .filter((part) => part.length > 0)
    .map((part) => ({
      text: part,
      hit: terms.some((term) => term.toLowerCase() === part.toLowerCase()),
    }))
}

async function runSearch(): Promise<void> {
  if (!query.value.trim() || searching.value) return
  searching.value = true
  error.value = ''
  askResult.value = null
  try {
    searchResult.value = await knowledgeApi.search(query.value.trim(), 10)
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
    askResult.value = await knowledgeApi.ask(query.value.trim(), 8)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    asking.value = false
  }
}
</script>

<template>
  <div class="space-y-4">
    <div class="flex flex-col gap-2 sm:flex-row">
      <input
        v-model="query"
        class="min-w-0 flex-1 rounded-xl border border-[#e4e8f0] bg-white px-4 py-3 text-[14px] text-ink outline-none placeholder:text-muted focus:border-brand/50 focus:ring-2 focus:ring-brand/10"
        placeholder="搜索你的知识库，例如：我最近在关注什么"
        @keyup.enter="runSearch"
      />
      <button type="button" class="btn shrink-0" :disabled="searching || !query.trim()" @click="runSearch">
        <Search v-if="!searching" :size="15" class="mr-1.5 inline" />
        <LoaderCircle v-else :size="15" class="mr-1.5 inline animate-spin" />
        检索
      </button>
      <button type="button" class="btn ghost shrink-0" :disabled="asking || !query.trim()" @click="runAsk">
        <Sparkles :size="15" class="mr-1.5 inline" />问答
      </button>
    </div>

    <p v-if="error" class="rounded-xl border border-red-100 bg-red-50 px-4 py-2.5 text-[13px] text-[#b42318]">{{ error }}</p>

    <div v-if="askResult" class="card animate-fade-up">
      <div class="card-head">
        <h2 class="text-[15px] font-semibold text-ink">回答</h2>
        <span v-if="askResult.profile_used" class="badge gray">已结合画像</span>
      </div>
      <p class="mt-3 whitespace-pre-wrap text-[14px] leading-7 text-ink">{{ askResult.answer }}</p>
      <div v-if="askResult.sources.length" class="mt-4 border-t border-[#eef0f6] pt-3">
        <p class="mb-2 text-[11px] font-semibold tracking-wider text-muted">来源</p>
        <p v-for="source in askResult.sources.slice(0, 6)" :key="source.chunk_id" class="truncate font-mono text-[11.5px] text-muted">{{ source.rel_path }}</p>
      </div>
    </div>

    <div v-if="searchResult" class="space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <p class="text-[12px] text-muted">
          共 {{ searchResult.items.length }} 条结果{{ searchResult.used_vector ? ' · 语义' : '' }}{{ searchResult.used_bm25 ? ' · 关键词' : '' }}
        </p>
        <p class="text-[11px] text-muted">按相关度排序</p>
      </div>
      <p v-if="!searchResult.items.length" class="rounded-[14px] border border-dashed border-[#e4e8f0] py-8 text-center text-[13px] text-muted">没有找到相关内容</p>
      <article
        v-for="(item, index) in searchResult.items"
        :key="item.chunk_id"
        class="group rounded-[18px] border border-[#eef0f6] bg-white p-4 transition-all hover:-translate-y-0.5 hover:border-brand/30 hover:shadow-glow"
      >
        <div class="flex items-start gap-3">
          <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-[12px] bg-[#eef0ff] text-brand">
            <FileText :size="18" />
          </span>
          <div class="min-w-0 flex-1">
            <div class="flex items-start justify-between gap-3">
              <div class="min-w-0">
                <p class="truncate text-[14px] font-semibold text-ink">{{ fileName(item.rel_path) }}</p>
                <p class="mt-0.5 truncate font-mono text-[11px] text-muted">{{ item.rel_path }}</p>
              </div>
              <span
                class="shrink-0 rounded-full px-2.5 py-1 text-[10.5px] font-semibold"
                :class="relevanceClass(index)"
              >{{ relevanceLabel(index) }}</span>
            </div>
          </div>
        </div>

        <div class="mt-3 rounded-[14px] border border-[#eef0f6] bg-[#f8fafc] p-3.5">
          <p class="flex items-center gap-1.5 text-[11px] font-semibold text-muted">
            <Quote :size="13" />匹配内容
          </p>
          <p class="mt-1.5 line-clamp-5 whitespace-pre-wrap text-[13px] leading-6 text-ink">
            <template v-for="(part, partIndex) in highlightParts(item.snippet, searchResult.query)" :key="partIndex">
              <mark v-if="part.hit" class="rounded bg-[#fff1b8] px-0.5 text-[#7a4b00]">{{ part.text }}</mark>
              <template v-else>{{ part.text }}</template>
            </template>
          </p>
        </div>

        <div class="mt-3 flex flex-wrap items-center gap-2">
          <span class="badge gray">{{ item.file_type.toUpperCase() }}</span>
          <span class="text-[11px] text-muted">内容片段 · {{ searchResult.used_vector ? '语义检索' : '关键词检索' }}</span>
        </div>
      </article>
    </div>

    <div v-if="!searchResult && !askResult && !error" class="rounded-[14px] border border-dashed border-[#e4e8f0] py-10 text-center">
      <p class="text-[14px] text-muted">先扫描本地文件夹，再在这里检索或提问</p>
    </div>
  </div>
</template>
