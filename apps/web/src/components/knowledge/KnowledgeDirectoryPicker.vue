<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { ArrowRight, Check, ChevronUp, Folder, FolderOpen, LoaderCircle, X } from 'lucide-vue-next'
import {
  knowledgeApi,
  type KnowledgeDirectoryEntry,
  type KnowledgeDirectoryListing,
} from '../../api/knowledge'
import { friendlyError } from '../../utils/friendly'

const props = defineProps<{ open: boolean }>()
const emit = defineEmits<{
  close: []
  select: [path: string]
}>()

const listing = ref<KnowledgeDirectoryListing | null>(null)
const loading = ref(false)
const error = ref('')

async function load(path?: string): Promise<void> {
  loading.value = true
  error.value = ''
  try {
    listing.value = await knowledgeApi.browseDirectories(path)
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loading.value = false
  }
}

function close(): void {
  emit('close')
}

function enter(entry: KnowledgeDirectoryEntry): void {
  void load(entry.path)
}

function goUp(): void {
  if (listing.value?.parent) void load(listing.value.parent)
}

function choose(path: string): void {
  if (!path) return
  emit('select', path)
}

function onKeydown(event: KeyboardEvent): void {
  if (props.open && event.key === 'Escape') close()
}

watch(
  () => props.open,
  (open) => {
    if (open) void load()
  },
)

onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-[120] flex items-center justify-center bg-[#111827]/35 p-4 backdrop-blur-sm"
      @click.self="close"
    >
      <section
        class="w-full max-w-[640px] overflow-hidden rounded-[24px] border border-white/80 bg-white shadow-[0_28px_80px_rgba(23,32,51,0.22)]"
        role="dialog"
        aria-modal="true"
        aria-labelledby="directory-picker-title"
      >
        <header class="relative overflow-hidden bg-gradient-to-r from-[#4f46e5] to-[#14b8a6] px-6 py-5 text-white">
          <div class="pointer-events-none absolute -right-10 -top-16 h-40 w-40 rounded-full bg-white/15 blur-2xl" />
          <div class="pointer-events-none absolute -bottom-20 left-16 h-32 w-32 rounded-full bg-white/10 blur-2xl" />
          <div class="relative flex items-start justify-between gap-4">
            <div>
              <h2 id="directory-picker-title" class="text-[18px] font-semibold tracking-tight">选择本地目录</h2>
              <p class="mt-1 text-[12px] text-white/75">仅显示运行 Cairn 的服务端可读取的文件夹</p>
            </div>
            <button
              type="button"
              class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-white/30 bg-white/10 transition-colors hover:bg-white/20"
              aria-label="关闭目录选择"
              @click="close"
            >
              <X :size="16" />
            </button>
          </div>
        </header>

        <div class="p-5">
          <div class="flex items-center gap-2 rounded-[16px] border border-[#e8eaf2] bg-[#f8fafc] p-2.5">
            <button
              type="button"
              class="flex h-9 w-9 shrink-0 items-center justify-center rounded-[11px] border border-[#e4e8f0] bg-white text-[#667085] transition-colors hover:border-brand/40 hover:text-brand disabled:cursor-not-allowed disabled:opacity-40"
              :disabled="!listing?.parent || loading"
              aria-label="返回上级目录"
              @click="goUp"
            >
              <ChevronUp :size="17" />
            </button>
            <div class="min-w-0 flex-1">
              <p class="text-[10px] font-semibold uppercase tracking-[0.16em] text-[#98a2b3]">当前目录</p>
              <p class="truncate font-mono text-[13px] font-medium text-[#172033]">
                {{ listing?.current || '此电脑 / 根目录' }}
              </p>
            </div>
            <LoaderCircle v-if="loading" :size="17" class="animate-spin text-brand" />
          </div>

          <div class="mt-4 flex items-center justify-between">
            <p class="text-[13px] font-semibold text-[#172033]">文件夹</p>
            <p v-if="listing?.truncated" class="text-[11px] text-[#98a2b3]">仅显示前 400 项</p>
          </div>

          <div class="mt-2 min-h-[230px] max-h-[320px] overflow-y-auto rounded-[16px] border border-[#eef0f6] bg-white">
            <p v-if="error" class="m-4 rounded-[12px] border border-red-100 bg-red-50 px-3 py-2 text-[12px] text-[#b42318]">
              {{ error }}
            </p>
            <div v-else-if="loading && !listing" class="flex h-[228px] items-center justify-center gap-2 text-[13px] text-[#667085]">
              <LoaderCircle :size="16" class="animate-spin text-brand" />正在读取目录…
            </div>
            <div v-else-if="!listing?.entries.length" class="flex h-[228px] flex-col items-center justify-center gap-2 text-[13px] text-[#667085]">
              <FolderOpen :size="24" class="text-[#98a2b3]" />
              <span>这个目录下没有可显示的文件夹</span>
            </div>
            <div v-else class="divide-y divide-[#f2f4f8]">
              <div
                v-for="entry in listing.entries"
                :key="entry.path"
                class="group flex items-center gap-1 px-2 py-1 transition-colors hover:bg-[#f8f9ff]"
              >
                <button
                  type="button"
                  class="flex min-w-0 flex-1 items-center gap-3 rounded-[10px] px-2 py-2 text-left"
                  :aria-label="`进入文件夹 ${entry.name}`"
                  @click="enter(entry)"
                >
                  <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-[11px] bg-[#eef0ff] text-brand">
                    <Folder :size="17" />
                  </span>
                  <span class="min-w-0 flex-1">
                    <span class="block truncate text-[13px] font-medium text-[#172033]">{{ entry.name }}</span>
                    <span class="mt-0.5 block truncate font-mono text-[11px] text-[#98a2b3]">{{ entry.path }}</span>
                  </span>
                </button>
                <button
                  type="button"
                  class="flex shrink-0 items-center gap-1 rounded-[10px] border border-[#e4e8f0] bg-white px-2.5 py-1.5 text-[12px] font-medium text-brand opacity-0 transition-all hover:border-brand/40 focus-visible:opacity-100 group-hover:opacity-100"
                  :aria-label="`选择文件夹 ${entry.name}`"
                  @click="choose(entry.path)"
                >
                  <Check :size="13" />选择
                </button>
              </div>
            </div>
          </div>

          <div class="mt-4 flex flex-wrap items-center justify-between gap-3">
            <p class="max-w-[330px] text-[11px] leading-relaxed text-[#667085]">
              选择后仍需在来源卡片中确认“保存并开始使用”。
            </p>
            <button
              type="button"
              class="btn small flex items-center gap-1.5"
              :disabled="!listing?.current || loading"
              @click="choose(listing?.current || '')"
            >
              选择当前目录 <ArrowRight :size="14" />
            </button>
          </div>
        </div>
      </section>
    </div>
  </Teleport>
</template>
