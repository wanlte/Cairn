import type { ProfileSnapshot } from '../types'

export interface ProfileSummarySection {
  title: string
  paragraphs: string[]
  highlight?: string
  tags?: string[]
}

export interface ProfileSummaryModel {
  headline: string
  subtitle: string
  digest: string
  period: string
  sections: ProfileSummarySection[]
  pullQuote: string
  caveat: string
  tags: string[]
  footer: string
}

const GROUPS: Array<{ key: string; label: string; hint: string }> = [
  { key: 'identity_background', label: '身份与技术背景', hint: '你是谁、熟悉什么' },
  { key: 'cognitive_style', label: '思考方式', hint: '你通常怎么想问题' },
  { key: 'attention_trajectory', label: '关注方向', hint: '最近更在意什么' },
  { key: 'high_frequency_pitfalls', label: '常见坑', hint: '容易反复遇到的坎' },
  { key: 'growth_signals', label: '成长信号', hint: '正在变好的地方' },
]

const EMPTY_TEXT = '这一块还没记下足够的事例，等下次聊到再补上。'

export const sampleProfileSummary: ProfileSummaryModel = {
  headline: '这一阶段的你',
  subtitle: '从最近的对话里，看见你正在成为的样子',
  period: '示例',
  digest:
    '你正在把模糊的在意变成具体的选择。比起“应该怎么做”，你更在意“这件事对我意味着什么”。有几处反复出现的卡点，值得下次再停一停。',
  sections: [
    {
      title: '身份与技术背景',
      paragraphs: [
        '你习惯先把事情放进真实场景里再判断，抽象的道理要能落到具体的人身上才算数。',
        '你对技术有耐心，但更在意它最后解决了谁的什么问题。',
      ],
      highlight: '你习惯先把事情放进真实场景里再判断。',
      tags: ['场景优先', '技术背景', '务实'],
    },
    {
      title: '思考方式',
      paragraphs: [
        '你会先找这件事和自己经验里哪一段相像，再决定要不要采纳一个建议。',
        '你不太相信一步到位的答案，更愿意留一个可以回头修正的余地。',
      ],
      highlight: '你不太相信一步到位的答案。',
      tags: ['类比思维', '留有余地'],
    },
    {
      title: '关注方向',
      paragraphs: ['最近你更在意的是：怎么把想做的事真正推进下去，而不是一直停在准备阶段。'],
      highlight: '少准备一点，先让事情发生。',
      tags: ['行动', '推进感'],
    },
    {
      title: '常见坑',
      paragraphs: ['你在信息还不完整时会反复等待，等来的往往是更复杂的局面。'],
      highlight: '等待不是更稳妥，只是把选择推迟了。',
      tags: ['过度准备', '决策'],
    },
    {
      title: '成长信号',
      paragraphs: ['你已经开始区分“别人觉得应该”和“我真的想要”，这个变化比结果更重要。'],
      highlight: '你开始听见自己的判断了。',
      tags: ['自我确认', '在做'],
    },
  ],
  pullQuote: '我不需要马上给出答案，但我需要知道自己为什么这么选。',
  caveat: '这份总结来自已经记录下来的对话，偏向最近这段时间；没聊到的部分，先留白。',
  tags: ['阶段性画像', '从对话里长出来', '随记录更新'],
  footer: 'Cairn · 阶段性画像总结',
}

export function buildProfileSummaryModel(snapshot: ProfileSnapshot): ProfileSummaryModel {
  const grouped = new Map<string, string[]>()
  for (const claim of snapshot.claims) {
    if (claim.is_deleted) continue
    const value = claim.value.trim()
    if (!value) continue
    const list = grouped.get(claim.group) || []
    list.push(value)
    grouped.set(claim.group, list)
  }

  const sections: ProfileSummarySection[] = GROUPS.map((group) => {
    const values = (grouped.get(group.key) || []).slice(0, 4)
    return {
      title: group.label,
      paragraphs: values.length ? values : [EMPTY_TEXT],
      highlight: values[0],
      tags: values.length ? [group.hint] : [],
    }
  })

  const all = [...grouped.values()].flat()
  const first = all[0] || ''
  const digest = all.length
    ? `这一阶段，你留下了 ${all.length} 条关于自己的描述。${first.length > 60 ? `${first.slice(0, 60)}…` : first}`
    : '还没有足够的记录，先聊几次再来看这张卡片。'

  return {
    headline: '这一阶段的你',
    subtitle: '从你留下的对话里，慢慢长出来的一份画像',
    period: snapshot.period,
    digest,
    sections,
    pullQuote: first || '先记下来，再慢慢看清。',
    caveat:
      all.length < 5
        ? '记录还不多，这张卡片会随着新对话慢慢变清楚。'
        : '这份总结来自已经记录下来的对话，偏向最近这段时间；没聊到的部分，先留白。',
    tags: GROUPS.filter((group) => grouped.has(group.key)).map((group) => group.label),
    footer: 'Cairn · 阶段性画像总结',
  }
}
