<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { BookOpen, Check, Layers, LoaderCircle, Pencil, Plus, Star, Trash2 } from 'lucide-vue-next'
import { knowledgeApi, type KnowledgeSource } from '../../api/knowledge'
import type { KnowledgeCollection } from '../../types'
import { friendlyError } from '../../utils/friendly'

const props = defineProps<{ sources: KnowledgeSource[] }>()
const emit = defineEmits<{ changed: [] }>()

const collections = ref<KnowledgeCollection[]>([])
const name = ref('')
const description = ref('')
const sourceIds = ref<number[]>([])
const editingId = ref<number | null>(null)
const loading = ref(false)
const saving = ref(false)
const error = ref('')

const sourceNames = computed(() => new Map(props.sources.map((source) => [source.id, source.root_path])))

function resetForm(): void {
  editingId.value = null
  name.value = ''
  description.value = ''
  sourceIds.value = []
}

async function load(): Promise<void> {
  loading.value = true
  error.value = ''
  try {
    collections.value = await knowledgeApi.collections()
    if (!collections.value.length) resetForm()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    loading.value = false
  }
}

function edit(collection: KnowledgeCollection): void {
  editingId.value = collection.id
  name.value = collection.name
  description.value = collection.description
  sourceIds.value = [...collection.source_ids]
}

async function save(): Promise<void> {
  if (!name.value.trim() || saving.value) return
  saving.value = true
  error.value = ''
  try {
    if (editingId.value != null) {
      await knowledgeApi.updateCollection(editingId.value, {
        name: name.value.trim(),
        description: description.value.trim(),
        source_ids: sourceIds.value,
      })
    } else {
      await knowledgeApi.createCollection({
        name: name.value.trim(),
        description: description.value.trim(),
        source_ids: sourceIds.value,
      })
    }
    resetForm()
    await load()
    emit('changed')
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    saving.value = false
  }
}

async function setDefault(collection: KnowledgeCollection): Promise<void> {
  try {
    await knowledgeApi.updateCollection(collection.id, { is_default: true })
    await load()
    emit('changed')
  } catch (err) {
    error.value = friendlyError(err)
  }
}

async function remove(collection: KnowledgeCollection): Promise<void> {
  if (!window.confirm(`删除「${collection.name}」？已扫描的文件不会删除。`)) return
  try {
    await knowledgeApi.deleteCollection(collection.id)
    if (editingId.value === collection.id) resetForm()
    await load()
    emit('changed')
  } catch (err) {
    error.value = friendlyError(err)
  }
}

function toggleSource(id: number): void {
  const index = sourceIds.value.indexOf(id)
  if (index >= 0) sourceIds.value.splice(index, 1)
  else sourceIds.value.push(id)
}

function sourceLabel(id: number): string {
  const path = sourceNames.value.get(id)
  return path ? path.split(/[\\/]/).filter(Boolean).slice(-2).join(' / ') : `来源 #${id}`
}

onMounted(load)
</script>

<template>
  <section class="rounded-[22px] border border-white/80 bg-white/90 p-4 shadow-soft">
    <div class="flex items-start justify-between gap-3">
      <div class="flex items-center gap-2.5">
        <span class="flex h-9 w-9 items-center justify-center rounded-[12px] bg-gradient-to-br from-brand to-brand-teal text-white shadow-glow">
          <Layers :size="17" />
        </span>
        <div>
          <h2 class="text-[14px] font-semibold text-ink">命名知识库</h2>
          <p class="mt-0.5 text-[11px] text-muted">把多个来源组合成首页可引用的资料集</p>
        </div>
      </div>
      <button type="button" class="btn ghost small" :disabled="loading" @click="load">
        <LoaderCircle v-if="loading" :size="13" class="animate-spin" />
        <Check v-else :size="13" />
        刷新
      </button>
    </div>

    <p v-if="error" class="mt-3 rounded-[12px] border border-red-100 bg-red-50 px-3 py-2 text-[12px] text-[#b42318]">{{ error }}</p>

    <div class="mt-4 space-y-2">
      <p v-if="!collections.length && !loading" class="rounded-[14px] border border-dashed border-[#e4e8f0] px-3 py-4 text-center text-[12px] text-muted">
        还没有命名知识库，先在下方创建一个
      </p>
      <article
        v-for="collection in collections"
        :key="collection.id"
        class="group rounded-[15px] border border-[#eef0f6] bg-[#fafbff] px-3 py-2.5 transition-all hover:border-brand/30"
      >
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0">
            <div class="flex items-center gap-1.5">
              <BookOpen :size="13" class="shrink-0 text-brand" />
              <p class="truncate text-[13px] font-semibold text-ink">{{ collection.name }}</p>
              <span v-if="collection.is_default" class="rounded-full bg-[#e8f8f4] px-1.5 py-0.5 text-[9px] font-semibold text-[#0f766e]">默认</span>
            </div>
            <p v-if="collection.description" class="mt-1 line-clamp-2 text-[11px] leading-relaxed text-muted">{{ collection.description }}</p>
            <p class="mt-1 truncate text-[10px] text-[#98a2b3]">{{ collection.source_ids.length }} 个来源 · {{ collection.source_ids.map(sourceLabel).join('、') || '未绑定来源' }}</p>
          </div>
          <div class="flex shrink-0 items-center gap-1">
            <button
              v-if="!collection.is_default"
              type="button"
              class="rounded-[9px] p-1.5 text-[#98a2b3] transition-colors hover:bg-[#eef0ff] hover:text-brand"
              aria-label="设为默认知识库"
              @click="setDefault(collection)"
            >
              <Star :size="13" />
            </button>
            <button
              type="button"
              class="rounded-[9px] p-1.5 text-[#98a2b3] transition-colors hover:bg-[#eef0ff] hover:text-brand"
              aria-label="编辑知识库"
              @click="edit(collection)"
            >
              <Pencil :size="13" />
            </button>
            <button
              type="button"
              class="rounded-[9px] p-1.5 text-[#98a2b3] transition-colors hover:bg-red-50 hover:text-[#b42318]"
              aria-label="删除知识库"
              @click="remove(collection)"
            >
              <Trash2 :size="13" />
            </button>
          </div>
        </div>
      </article>
    </div>

    <form class="mt-4 border-t border-[#eef0f6] pt-4" @submit.prevent="save">
      <div class="flex items-center justify-between gap-2">
        <p class="text-[12px] font-semibold text-ink">{{ editingId ? '编辑知识库' : '新建知识库' }}</p>
        <button v-if="editingId" type="button" class="text-[11px] text-muted hover:text-brand" @click="resetForm">取消编辑</button>
      </div>
      <label class="mt-3 block">
        <span class="mb-1 block text-[10px] font-semibold uppercase tracking-[0.12em] text-[#98a2b3]">名称</span>
        <input v-model="name" class="w-full rounded-[11px] border border-[#e4e8f0] bg-white px-3 py-2 text-[12px] text-ink outline-none transition-colors focus:border-brand/50" placeholder="例如：面试准备" maxlength="80" />
      </label>
      <label class="mt-2 block">
        <span class="mb-1 block text-[10px] font-semibold uppercase tracking-[0.12em] text-[#98a2b3]">说明</span>
        <input v-model="description" class="w-full rounded-[11px] border border-[#e4e8f0] bg-white px-3 py-2 text-[12px] text-ink outline-none transition-colors focus:border-brand/50" placeholder="这套资料主要用来回答什么" maxlength="512" />
      </label>
      <div class="mt-3">
        <p class="mb-1.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-[#98a2b3]">包含来源</p>
        <div class="max-h-[128px] space-y-1 overflow-y-auto rounded-[12px] border border-[#eef0f6] bg-white p-2">
          <p v-if="!props.sources.length" class="py-2 text-center text-[11px] text-muted">先添加一个本地来源</p>
          <label
            v-for="source in props.sources"
            :key="source.id"
            class="flex cursor-pointer items-center gap-2 rounded-[8px] px-1.5 py-1 text-[11px] text-[#5b6478] hover:bg-[#f8f9ff]"
          >
            <input
              type="checkbox"
              class="h-3.5 w-3.5 rounded border-[#cfd4e0] text-brand focus:ring-brand/30"
              :checked="sourceIds.includes(source.id)"
              @change="toggleSource(source.id)"
            />
            <span class="truncate">{{ sourceLabel(source.id) }}</span>
          </label>
        </div>
      </div>
      <button type="submit" class="btn small mt-3 flex w-full items-center justify-center gap-1.5" :disabled="saving || !name.trim()">
        <LoaderCircle v-if="saving" :size="13" class="animate-spin" />
        <Plus v-else :size="13" />
        {{ editingId ? '保存修改' : '创建知识库' }}
      </button>
    </form>
  </section>
</template>
