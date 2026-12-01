<script setup lang="ts">
import { Database, FileKey2, Globe2, HardDrive, LockKeyhole, ShieldCheck } from 'lucide-vue-next'
import WorkbenchShell from '../components/WorkbenchShell.vue'

const providers = [
  { name: 'OpenAI 兼容接口', scope: '复盘时选中的对话片段', status: '按当前模型配置' },
  { name: '本地模型', scope: '仅在本机推理，不离开设备', status: '取决于服务地址' },
]
</script>

<template>
  <WorkbenchShell eyebrow="PRIVACY & DATA FLOW" title="隐私与数据流向" description="清楚知道数据在哪里、谁会读取、什么时候会离开本机。默认脱敏，选择权始终在你手里。">
    <section class="workbench-panel rounded-2xl p-6">
      <h2 class="text-[17px] font-semibold">一次复盘的数据旅程</h2>
      <div class="mt-6 grid gap-4 md:grid-cols-[1fr_auto_1fr_auto_1fr] md:items-center">
        <div class="rounded-2xl border border-[#3DD6C3]/15 bg-[#3DD6C3]/5 p-5"><HardDrive :size="22" class="text-[#3DD6C3]" /><h3 class="mt-3 text-sm font-semibold">本地文件</h3><p class="mt-1 text-xs leading-5 text-[#7386A3]">仅读取你配置的目录或主动粘贴的内容</p></div>
        <span class="hidden text-center text-[#3DD6C3] md:block">→</span>
        <div class="rounded-2xl border border-[#6C7CFF]/15 bg-[#6C7CFF]/5 p-5"><Database :size="22" class="text-[#9BA8FF]" /><h3 class="mt-3 text-sm font-semibold">Cairn 数据库</h3><p class="mt-1 text-xs leading-5 text-[#7386A3]">PostgreSQL 保存事实、证据与处理结果</p></div>
        <span class="hidden text-center text-[#F2B866] md:block">→</span>
        <div class="rounded-2xl border border-[#F2B866]/15 bg-[#F2B866]/5 p-5"><Globe2 :size="22" class="text-[#F2B866]" /><h3 class="mt-3 text-sm font-semibold">模型 Provider</h3><p class="mt-1 text-xs leading-5 text-[#7386A3]">仅发送必要的脱敏片段，由你选择模型</p></div>
      </div>
    </section>
    <div class="mt-5 grid gap-5 lg:grid-cols-2">
      <section class="workbench-panel rounded-2xl p-6"><h2 class="flex items-center gap-2 text-[17px] font-semibold"><ShieldCheck :size="18" class="text-[#3DD6C3]" />Cairn 不会做什么</h2><ul class="mt-4 space-y-3 text-sm text-[#9BACC7]"><li class="flex gap-3"><LockKeyhole :size="16" class="mt-0.5 shrink-0 text-[#3DD6C3]" />不读取 Cookie、登录态或浏览器历史</li><li class="flex gap-3"><LockKeyhole :size="16" class="mt-0.5 shrink-0 text-[#3DD6C3]" />不逆向抓取受登录保护的页面</li><li class="flex gap-3"><LockKeyhole :size="16" class="mt-0.5 shrink-0 text-[#3DD6C3]" />不自动上传 Vault 导出文件</li></ul></section>
      <section class="workbench-panel rounded-2xl p-6"><h2 class="flex items-center gap-2 text-[17px] font-semibold"><FileKey2 :size="18" class="text-[#9BA8FF]" />模型与凭证</h2><article v-for="provider in providers" :key="provider.name" class="mt-4 rounded-xl border border-white/8 p-4"><div class="flex items-center justify-between"><p class="text-sm font-medium">{{ provider.name }}</p><span class="rounded-full bg-white/5 px-2 py-1 text-[10px] text-[#7386A3]">{{ provider.status }}</span></div><p class="mt-2 text-xs text-[#7386A3]">可发送范围：{{ provider.scope }}</p></article><p class="mt-4 text-[11px] leading-5 text-[#7386A3]">实际 Provider 与脱敏开关以模型配置为准。请勿在分享链接中携带访问令牌。</p></section>
    </div>
  </WorkbenchShell>
</template>
