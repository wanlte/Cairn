<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft, Download, FileCode2 } from 'lucide-vue-next'
import { workspace } from '../stores/workspace'

const route = useRoute()
const router = useRouter()

const message = computed(() =>
  workspace.state.messages.find((item) => item.id === route.params.messageId),
)
const html = computed(() => message.value?.htmlArtifact || '')

function download(): void {
  if (!html.value) return
  const blob = new Blob([html.value], { type: 'text/html;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'Cairn-完整卡片.html'
  link.click()
  URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="relative min-h-[calc(100vh_-_68px)] bg-canvas px-5 pb-8 pt-6">
    <div class="pointer-events-none absolute -left-20 -top-20 h-72 w-72 rounded-full bg-brand-teal/10 blur-3xl" />

    <div class="relative mx-auto max-w-[1040px]">
      <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <button
            type="button"
            class="flex h-9 w-9 items-center justify-center rounded-full border border-line bg-white/80 text-muted transition-colors hover:border-brand/40 hover:text-brand"
            aria-label="返回对话"
            @click="router.push({ name: 'home' })"
          >
            <ArrowLeft :size="17" />
          </button>
          <div>
            <h1 class="text-[24px] font-semibold tracking-tight text-ink">完整卡片</h1>
            <p class="mt-0.5 text-[12px] text-muted">回答里的完整内容，点开就能看，也能带走</p>
          </div>
        </div>
        <button v-if="html" type="button" class="btn small" @click="download">
          <Download :size="14" class="mr-1 inline" /> 下载 HTML
        </button>
      </div>

      <div
        v-if="!html"
        class="flex flex-col items-center justify-center rounded-[22px] border border-dashed border-line bg-white/70 px-6 py-20 text-center"
      >
        <span class="flex h-12 w-12 items-center justify-center rounded-2xl bg-brand/10 text-brand">
          <FileCode2 :size="22" />
        </span>
        <p class="mt-4 text-[15px] font-medium text-ink">这张卡片不在当前会话里</p>
        <p class="mt-1.5 text-[13px] text-muted">回到对话页重新打开这条回答，就能再看一次</p>
        <button type="button" class="btn small mt-5" @click="router.push({ name: 'home' })">回到对话</button>
      </div>

      <div v-else class="overflow-hidden rounded-[22px] border border-white bg-white shadow-glow">
        <iframe
          :srcdoc="html"
          sandbox="allow-same-origin"
          class="h-[calc(100vh_-_210px)] min-h-[520px] w-full border-0 bg-white"
          title="完整卡片内容"
        />
      </div>
    </div>
  </div>
</template>
