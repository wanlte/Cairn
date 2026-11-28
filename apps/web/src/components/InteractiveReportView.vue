<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { renderInteractiveReportHtml } from '../reports/interactiveReportHtml'
import type { StoryPayload } from '../reports/storyModel'

type ActionStatus = 'VERIFIED' | 'PENDING'

interface ActionToggle {
  actionId: number
  reportId: number
  status: ActionStatus
}

interface IncomingMessage {
  source?: string
  type?: string
  height?: number
  actionId?: number
  reportId?: number
  status?: ActionStatus
}

const props = defineProps<{ payload: StoryPayload }>()
const emit = defineEmits<{ (event: 'action-toggle', value: ActionToggle): void }>()

const frame = ref<HTMLIFrameElement | null>(null)
const height = ref(820)
const html = computed(() => renderInteractiveReportHtml(props.payload))

function onMessage(event: MessageEvent): void {
  const data = event.data as IncomingMessage
  if (!data || data.source !== 'cairn-interactive-report') return
  if (frame.value && event.source !== frame.value.contentWindow) return
  if (data.type === 'cairn:height' && typeof data.height === 'number') {
    height.value = Math.max(360, data.height)
  }
  if (
    data.type === 'cairn:action-toggle' &&
    typeof data.actionId === 'number' &&
    typeof data.reportId === 'number' &&
    (data.status === 'VERIFIED' || data.status === 'PENDING')
  ) {
    emit('action-toggle', {
      actionId: data.actionId,
      reportId: data.reportId,
      status: data.status,
    })
  }
}

function postActionState(value: ActionToggle): void {
  const target = frame.value?.contentWindow
  if (!target) return
  target.postMessage(
    {
      source: 'cairn-parent',
      type: 'cairn:action-state',
      actionId: value.actionId,
      reportId: value.reportId,
      status: value.status,
    },
    '*',
  )
}

onMounted(() => window.addEventListener('message', onMessage))
onBeforeUnmount(() => window.removeEventListener('message', onMessage))
defineExpose({ postActionState })
</script>

<template>
  <iframe
    ref="frame"
    class="w-full rounded-[22px] border border-[#eef0f6] bg-white shadow-soft"
    :srcdoc="html"
    :style="{ height: `${height}px` }"
    sandbox="allow-scripts"
    title="互动复盘报告"
  />
</template>
