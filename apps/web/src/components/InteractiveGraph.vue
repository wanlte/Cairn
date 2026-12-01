<script setup lang="ts">
import { computed, ref } from 'vue'
import { Minus, Plus, RotateCcw } from 'lucide-vue-next'
import type { RelationGraph } from '../types'

const props = defineProps<{ graph: RelationGraph }>()
const emit = defineEmits<{ select: [node: { id: string; kind: string; label: string }] }>()
const scale = ref(1)
const offset = ref({ x: 0, y: 0 })
const dragging = ref(false)
let dragPoint = { x: 0, y: 0 }
const hovered = ref('')
const active = ref('')

const nodes = computed(() => props.graph.nodes.slice(0, 60).map((node, index, all) => {
  const ring = index < 8 ? 0 : index < 24 ? 1 : 2
  const count = ring === 0 ? Math.min(8, all.length) : ring === 1 ? Math.min(16, all.length - 8) : all.length - 24
  const position = ring === 0 ? index : ring === 1 ? index - 8 : index - 24
  const angle = position / Math.max(1, count) * Math.PI * 2 - Math.PI / 2
  const radius = ring === 0 ? 95 : ring === 1 ? 190 : 285
  return { ...node, x: 400 + Math.cos(angle) * radius, y: 300 + Math.sin(angle) * radius * .76, r: Math.min(22, 7 + Math.sqrt(Math.max(0, node.weight)) * 3) }
}))
const byId = computed(() => new Map(nodes.value.map((node) => [node.id, node])))
const edges = computed(() => props.graph.edges.flatMap((edge) => {
  const source = byId.value.get(edge.source), target = byId.value.get(edge.target)
  return source && target ? [{ ...edge, source, target }] : []
}))
const neighbors = computed(() => new Set(edges.value.filter((e) => e.source.id === active.value || e.target.id === active.value).flatMap((e) => [e.source.id, e.target.id])))

function select(id: string): void {
  active.value = id
  const node = byId.value.get(id)
  if (node) emit('select', { id: node.id, kind: node.kind, label: node.label })
}
function wheel(event: WheelEvent): void {
  event.preventDefault()
  scale.value = Math.max(.45, Math.min(2.5, scale.value - event.deltaY * .001))
}
function updateDragPoint(x: number, y: number): void {
  dragPoint = { x, y }
}
function down(event: PointerEvent): void {
  dragging.value = true
  updateDragPoint(event.clientX, event.clientY)
}
function move(event: PointerEvent): void {
  if (!dragging.value) return
  offset.value.x += event.clientX - dragPoint.x
  offset.value.y += event.clientY - dragPoint.y
  updateDragPoint(event.clientX, event.clientY)
}
</script>

<template>
  <div class="relative overflow-hidden rounded-2xl border border-white/10 bg-[#080D1B]/70">
    <div class="absolute left-4 top-4 z-10 flex gap-1 rounded-xl border border-white/10 bg-[#111A2E]/90 p-1">
      <button class="rounded-lg p-2 text-[#9BACC7] hover:bg-white/5 hover:text-white" aria-label="放大" @click="scale = Math.min(2.5, scale + .2)"><Plus :size="15" /></button>
      <button class="rounded-lg p-2 text-[#9BACC7] hover:bg-white/5 hover:text-white" aria-label="缩小" @click="scale = Math.max(.45, scale - .2)"><Minus :size="15" /></button>
      <button class="rounded-lg p-2 text-[#9BACC7] hover:bg-white/5 hover:text-white" aria-label="重置视图" @click="scale = 1; offset = { x: 0, y: 0 }"><RotateCcw :size="14" /></button>
    </div>
    <p v-if="graph.nodes.length > 60" class="absolute right-4 top-4 rounded-lg bg-[#F2B866]/10 px-3 py-2 text-[11px] text-[#F2B866]">首屏展示 60 个节点，请用筛选缩小范围</p>
    <svg v-if="nodes.length" viewBox="0 0 800 600" class="h-[580px] w-full cursor-grab touch-none active:cursor-grabbing" @wheel="wheel" @dragPointdown="down" @dragPointmove="move" @dragPointup="dragging = false" @click="active = ''">
      <defs><radialGradient id="nodeGlow"><stop offset="0%" stop-color="#3DD6C3" stop-opacity=".35" /><stop offset="100%" stop-color="#3DD6C3" stop-opacity="0" /></radialGradient></defs>
      <g :transform="`translate(${offset.x} ${offset.y}) translate(400 300) scale(${scale}) translate(-400 -300)`">
        <line v-for="(edge, index) in edges" :key="index" :x1="edge.source.x" :y1="edge.source.y" :x2="edge.target.x" :y2="edge.target.y" :stroke="active && (edge.source.id === active || edge.target.id === active) ? '#3DD6C3' : '#52627E'" :stroke-opacity="active && !neighbors.has(edge.source.id) ? .08 : .32" :stroke-width="Math.min(4, .7 + edge.weight * .3)" />
        <g v-for="node in nodes" :key="node.id" :opacity="active && active !== node.id && !neighbors.has(node.id) ? .22 : 1" tabindex="0" role="button" :aria-label="`${node.label}，查看证据`" class="cursor-dragPoint outline-none" @click.stop="select(node.id)" @keydown.enter="select(node.id)" @mouseenter="hovered = node.id" @mouseleave="hovered = ''">
          <circle :cx="node.x" :cy="node.y" :r="node.r * 2.8" fill="url(#nodeGlow)" :opacity="hovered === node.id || active === node.id ? 1 : .25" />
          <circle :cx="node.x" :cy="node.y" :r="node.r" :fill="node.kind === 'person' ? '#3DD6C3' : '#6C7CFF'" :stroke="hovered === node.id || active === node.id ? '#E8EEF7' : 'transparent'" stroke-width="1.5" />
          <text :x="node.x" :y="node.y + node.r + 15" text-anchor="middle" fill="#B7C6DB" font-size="11">{{ node.label.length > 12 ? `${node.label.slice(0, 12)}…` : node.label }}</text>
        </g>
      </g>
    </svg>
    <p v-else class="py-40 text-center text-sm text-[#7386A3]">还没有关系节点。先接入数据并重建图谱。</p>
    <div class="dragPoint-events-none absolute bottom-4 left-4 rounded-lg bg-black/30 px-3 py-2 text-[11px] text-[#7386A3]">{{ graph.nodes.length }} 节点 · {{ graph.edges.length }} 关系 · 拖拽平移 · 滚轮缩放</div>
  </div>
</template>
