import type { Component } from 'vue'
import {
  BookOpen,
  Download,
  HardDrive,
  Layers,
  MessageCircle,
  Search,
  Shield,
  Sparkles,
  UploadCloud,
} from 'lucide-vue-next'

export interface IntroFeature {
  index: string
  icon: Component
  title: string
  desc: string
}

export interface IntroMetric {
  value: number
  suffix: string
  label: string
  note: string
}

export interface IntroJourneyStep {
  index: string
  icon: Component
  title: string
  desc: string
  detail: string
}

export const introFeatures: IntroFeature[] = [
  { index: '01', icon: UploadCloud, title: '多平台对话导入', desc: 'Markdown、ZIP 与链接正文统一归一化，散落记录一处收拢。' },
  { index: '02', icon: BookOpen, title: '五段式成长复盘', desc: '从事件、判断到行动项，把一次回看写成能读懂的故事。' },
  { index: '03', icon: Layers, title: '成长画像与变化', desc: '五组维度增量更新，保留证据来源，也能看出想法怎么变。' },
  { index: '04', icon: Shield, title: '证据可追溯', desc: '每条结论都回指原始碎片，未验证的部分不会被硬写成结论。' },
  { index: '05', icon: MessageCircle, title: '对话式追问', desc: '带着具体问题继续聊，回答只从已有记录里找依据。' },
  { index: '06', icon: Download, title: '可分享互动报告', desc: '导出自带样式和动效的单文件 HTML，离线打开也能看。' },
  { index: '07', icon: HardDrive, title: '本地知识库', desc: '扫描 Markdown、PDF、Word 与代码文件，增量建立可检索的私人记忆。' },
  { index: '08', icon: Search, title: '全局检索问答', desc: '关键词与语义混合检索，回答回指来源文件，找得到也读得懂。' },
  { index: '09', icon: Sparkles, title: '个人洞察', desc: '统计最近关注与主题变化，再用模型写成几句人话。' },
]

export const introMetrics: IntroMetric[] = [
  { value: 18, suffix: '个', label: '产品迭代里程碑', note: '从草稿到可用，一路留下版本痕迹。' },
  { value: 5, suffix: '段', label: '复盘叙事段落', note: '事件、判断、变化、行动，各有位置。' },
  { value: 6, suffix: '维', label: '系统评测维度', note: '把一次回看拆成可对照的刻度。' },
  { value: 5, suffix: '位', label: '协作 Agent', note: '各司其职，串成一条复盘流水线。' },
  { value: 3, suffix: '类', label: '本地文件类型族', note: 'Markdown、PDF、Word 都能收进来。' },
]

export const introJourney: IntroJourneyStep[] = [
  { index: '01', icon: UploadCloud, title: '交给我', desc: '上传对话或粘贴链接', detail: '把散在各处的对话记录，一次性交进来。' },
  { index: '02', icon: HardDrive, title: '接入知识库', desc: '选择文件夹并增量扫描', detail: '让本地文件变成可检索的私人记忆。' },
  { index: '03', icon: BookOpen, title: '生成复盘', desc: '五段式结构自动整理', detail: '把一次回看，写成能读懂的故事。' },
  { index: '04', icon: Layers, title: '读懂变化', desc: '滚动浏览成长故事', detail: '看清想法在几次回看之间怎么变。' },
  { index: '05', icon: Search, title: '检索追问', desc: '带着证据继续问下去', detail: '回答只从已有记录里找依据。' },
  { index: '06', icon: Download, title: '导出分享', desc: '带走一份互动 HTML', detail: '离线打开，也能看到同样的故事。' },
]
