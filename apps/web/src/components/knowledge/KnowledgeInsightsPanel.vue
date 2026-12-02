<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { LoaderCircle, RefreshCw, Sparkles, TrendingUp } from 'lucide-vue-next'
import { knowledgeApi, type KnowledgeInsights } from '../../api/knowledge'
import { friendlyError } from '../../utils/friendly'

const data = ref<KnowledgeInsights | null>(null)
const loading = ref(false)
const polishing = ref(false)
const error = ref('')

async function load(withLlm = false): Promise<void> {
  loading.value = true
  error.value = ''
  try {
    data.value = await knowledgeApi.insights(14, withLlm)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loading.value = false
  }
}

async function polish(): Promise<void> {
  polishing.value = true
  error.value = ''
  try {
    data.value = await knowledgeApi.insights(14, true)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    polishing.value = false
  }
}

onMounted(() => load(false))
</script>

<template>
  <div class="space-y-4">
    <div class="flex items-center justify-between gap-3">
      <p class="text-[13px] text-muted">基于最近 14 天入库内容，统计最近关注、反复出现与上升主题。</p>
      <button type="button" class="btn ghost small" :disabled="loading" @click="load(false)">
        <RefreshCw v-if="!loading" :size="14" class="mr-1 inline" />
        <LoaderCircle v-else :size="14" class="mr-1 inline animate-spin" />
        刷新
      </button>
    </div>

    <p v-if="error" class="rounded-xl border border-red-100 bg-red-50 px-4 py-2.5 text-[13px] text-[#b42318]">{{ error }}</p>

    <template v-if="data">
      <div v-if="data.summary" class="rounded-[20px] border border-white bg-gradient-to-br from-white/95 to-[#eef0ff]/80 px-6 py-5 shadow-glow animate-fade-up">
        <p class="flex items-center gap-2 text-[11px] font-semibold tracking-[.14em] text-brand">
          <Sparkles :size="13" /> 洞察摘要
        </p>
        <p class="mt-2 whitespace-pre-wrap text-[15px] leading-7 text-ink">{{ data.summary }}</p>
      </div>

      <div v-else class="rounded-[20px] border border-[#eef0f6] bg-white px-6 py-5">
        <p class="text-[14px] text-ink">已经算出统计结果。想让模型用一句话总结，点击下面的按钮。</p>
        <button type="button" class="btn small mt-3" :disabled="polishing" @click="polish">
          <Sparkles v-if="!polishing" :size="14" class="mr-1.5 inline" />
          <LoaderCircle v-else :size="14" class="mr-1.5 inline animate-spin" />
          生成自然语言洞察
        </button>
      </div>

      <div class="grid gap-4 md:grid-cols-3">
        <section class="card animate-fade-up">
          <div class="card-head">
            <h2 class="text-[14px] font-semibold text-ink">最近关注</h2>
            <TrendingUp :size="14" class="text-brand" />
          </div>
          <ul class="mt-3 space-y-2">
            <li v-for="item in data.stats.recent_top_terms.slice(0, 8)" :key="item.term" class="flex items-center justify-between rounded-[12px] bg-[#f8fafc] px-3 py-2">
              <span class="text-[13px] text-ink">{{ item.term }}</span>
              <span class="text-[12px] text-muted">{{ item.count }}</span>
            </li>
          </ul>
        </section>

        <section class="card animate-fade-up" style="animation-delay: .06s">
          <div class="card-head">
            <h2 class="text-[14px] font-semibold text-ink">反复出现</h2>
          </div>
          <ul class="mt-3 space-y-2">
            <li v-for="item in data.stats.recurring_terms.slice(0, 8)" :key="item.term" class="flex items-center justify-between rounded-[12px] bg-[#f8fafc] px-3 py-2">
              <span class="text-[13px] text-ink">{{ item.term }}</span>
              <span class="text-[12px] text-muted">{{ item.count }}</span>
            </li>
          </ul>
        </section>

        <section class="card animate-fade-up" style="animation-delay: .12s">
          <div class="card-head">
            <h2 class="text-[14px] font-semibold text-ink">主题上升</h2>
          </div>
          <ul class="mt-3 space-y-2">
            <li v-for="item in data.stats.rising_terms.slice(0, 8)" :key="item.term" class="flex items-center justify-between rounded-[12px] bg-[#f8fafc] px-3 py-2">
              <span class="text-[13px] text-ink">{{ item.term }}</span>
              <span class="text-[12px] text-[#0f766e]">+{{ item.recent - item.previous }}</span>
            </li>
          </ul>
        </section>
      </div>

      <p class="text-[11.5px] text-muted">
        已入库 {{ data.stats.totals.files }} 个文件、{{ data.stats.totals.chunks }} 个片段。洞察为统计结果，仅作参考。
      </p>
    </template>

    <div v-else-if="loading" class="rounded-[14px] border border-dashed border-[#e4e8f0] py-12 text-center">
      <LoaderCircle :size="20" class="mx-auto animate-spin text-muted" />
    </div>

    <div v-else class="rounded-[14px] border border-dashed border-[#e4e8f0] py-10 text-center text-[13px] text-muted">还没有可分析的入库内容</div>
  </div>
</template>
