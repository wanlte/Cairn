import type { StoryAction, StoryChange, StoryEvent, StoryPayload, StoryReport, StoryTopic } from './storyModel'
import { interactiveReportScript, interactiveReportStyles } from './interactiveReportAssets'

export function escapeHtml(value: string | number | null | undefined): string {
  const text = value == null ? '' : String(value)
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function embedJson(value: unknown): string {
  return JSON.stringify(value)
    .replace(/</g, '\\u003c')
    .replace(/>/g, '\\u003e')
    .replace(/&/g, '\\u0026')
    .replace(/\u2028/g, '\\u2028')
    .replace(/\u2029/g, '\\u2029')
}

function renderChips(topics: StoryTopic[]): string {
  return topics
    .slice(0, 5)
    .map((topic) => `<span class="chip">${escapeHtml(topic.label)} · ${escapeHtml(topic.count)}</span>`)
    .join('')
}

function renderEvent(event: StoryEvent): string {
  const topics = event.topics.join(',')
  return `
    <article class="event-card reveal" data-topics="${escapeHtml(topics)}">
      <h3>${escapeHtml(event.title)}</h3>
      ${event.thinking ? `<p class="event-row"><strong>当时怎么想</strong>${escapeHtml(event.thinking)}</p>` : ''}
      ${event.outcome ? `<p class="event-row"><strong>后来怎么样</strong>${escapeHtml(event.outcome)}</p>` : ''}
    </article>`
}

function renderChange(change: StoryChange, index: number, reportId: number): string {
  return `
    <div class="compare-card reveal" data-compare-card="${index}" data-compare-report="${escapeHtml(reportId)}" ${index === 0 ? '' : 'hidden'}>
      <div class="compare-side"><strong>以前这么想</strong><br />${escapeHtml(change.before || '还没有记录')}</div>
      <div class="compare-arrow">→</div>
      <div class="compare-side after"><strong>现在更倾向</strong><br />${escapeHtml(change.after || '还在形成中')}</div>
    </div>`
}

function renderBars(topics: StoryTopic[]): string {
  if (!topics.length) return '<p class="empty">这次没有可用的主题统计。</p>'
  const max = Math.max(1, ...topics.map((topic) => topic.count))
  return topics
    .map((topic) => {
      const percent = Math.round((topic.count / max) * 100)
      return `<div class="bar-row"><span class="bar-label" title="${escapeHtml(topic.label)}">${escapeHtml(topic.label)}</span><span class="bar-track"><span class="bar-fill" style="display:block;width:${percent}%"></span></span><span class="bar-count">${escapeHtml(topic.count)} 次</span></div>`
    })
    .join('')
}

function renderAction(action: StoryAction, reportId: number): string {
  const done = action.status === 'VERIFIED'
  return `
    <div class="action-item ${done ? 'done' : ''}">
      <button type="button" class="action-check" data-action-toggle data-action-id="${escapeHtml(action.id)}" data-report-id="${escapeHtml(reportId)}" aria-pressed="${done}" aria-label="${done ? '已完成，点击撤销' : '标记完成'}">${done ? '✓' : '○'}</button>
      <div class="action-body">
        <p>${escapeHtml(action.content)}</p>
        ${action.verification ? `<small>怎么算做到：${escapeHtml(action.verification)}</small>` : ''}
        ${action.note ? `<small>我的记录：${escapeHtml(action.note)}</small>` : ''}
      </div>
    </div>`
}

function renderScene(report: StoryReport, mode: 'app' | 'export', active: boolean): string {
  const eventHtml = report.events.length
    ? report.events.map(renderEvent).join('')
    : '<p class="empty">这次没有特别标出来的事件。</p>'
  const changeHtml = report.changes.length
    ? report.changes.map((change, index) => renderChange(change, index, report.id)).join('')
    : '<p class="empty">这次没有记录到明显的想法变化。</p>'
  const actionHtml = report.actions.length
    ? report.actions.map((action) => renderAction(action, report.id)).join('')
    : '<p class="empty">这次没有定下行动项。</p>'
  const tabs = report.changes.length
    ? `<div class="compare-tabs">${report.changes.map((_, index) => `<button type="button" data-compare-tab="${index}" data-report-compare="${report.id}" class="${index === 0 ? 'active' : ''}">变化 ${index + 1}</button>`).join('')}</div>`
    : ''
  const topicButtons = ['全部', ...report.topics.map((topic) => topic.label)]
    .map((label, index) => `<button type="button" data-topic-button="${escapeHtml(label)}" class="${index === 0 ? 'active' : ''}">${escapeHtml(label)}</button>`)
    .join('')
  return `
  <section class="report-scene ${active ? 'active' : ''}" data-report-id="${escapeHtml(report.id)}">
    <nav class="rail">
      <a href="#events-${report.id}" data-chapter-link="events-${report.id}">发生了什么</a>
      <a href="#thinking-${report.id}" data-chapter-link="thinking-${report.id}">当时怎么想</a>
      <a href="#changes-${report.id}" data-chapter-link="changes-${report.id}">想法的变化</a>
      <a href="#actions-${report.id}" data-chapter-link="actions-${report.id}">下一步</a>
    </nav>

    <section id="events-${report.id}" class="chapter reveal">
      <div class="chapter-head"><h2>这一段的来龙去脉</h2><span>${escapeHtml(report.dateLabel)}</span></div>
      <div class="topic-filters">${topicButtons}</div>
      <div class="card-grid">${eventHtml}</div>
    </section>

    <section id="thinking-${report.id}" class="chapter reveal">
      <div class="chapter-head"><h2>当时怎么想</h2><span>从证据里整理出来的判断</span></div>
      <p>${escapeHtml(report.summary)}</p>
    </section>

    <section id="changes-${report.id}" class="chapter reveal">
      <div class="chapter-head"><h2>想法的变化</h2><span>${escapeHtml(report.changes.length)} 处</span></div>
      ${tabs}${changeHtml}
    </section>

    <section id="data-${report.id}" class="chapter reveal">
      <div class="chapter-head"><h2>精力花在了哪里</h2><span>点主题可筛选上面的事件</span></div>
      ${renderBars(report.topics)}
    </section>

    <section id="actions-${report.id}" class="chapter reveal">
      <div class="chapter-head"><h2>接下来做什么</h2><span id="action-count-${report.id}">已完成 0 / ${escapeHtml(report.actions.length)}</span></div>
      <div class="action-top"><span>勾选后进度会立即更新</span></div>
      <div class="bar-track" style="height:10px"><span id="action-progress-${report.id}" class="bar-fill" style="display:block;width:0%"></span></div>
      <div class="action-list" style="margin-top:14px">${actionHtml}</div>
      <div class="badges">
        <span id="badge-${report.id}-0" class="badge">开始行动</span>
        <span id="badge-${report.id}-1" class="badge">持续跟进</span>
        <span id="badge-${report.id}-2" class="badge">完成闭环</span>
      </div>
      ${mode === 'export' ? `<p id="offline-note-${report.id}" class="offline-note">这是离线分享版，勾选只在本页生效，不会写回你的账号。</p>` : ''}
    </section>
  </section>`
}

export function renderInteractiveReportHtml(payload: StoryPayload): string {
  const current = payload.reports.find((report) => report.id === payload.currentId) || payload.reports[0]
  const timeline = payload.reports
    .map((report) => `<button type="button" data-report-switch="${escapeHtml(report.id)}" class="${report.id === current?.id ? 'active' : ''}">${escapeHtml(report.dateLabel)}</button>`)
    .join('')
  const scenes = payload.reports
    .map((report) => renderScene(report, payload.mode, report.id === current?.id))
    .join('')
  const note = payload.mode === 'export' ? '离线分享版' : '互动预览'
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>${escapeHtml(current?.title || 'Cairn 成长复盘')}</title>
<style>${interactiveReportStyles}</style>
</head>
<body>
<div class="progress-track"><div id="progress-bar" class="progress-bar"></div></div>
<div class="page">
  <div class="glow one"></div><div class="glow two"></div>
  <main class="shell">
    <header class="topbar">
      <span class="brand"><span class="brand-mark">C</span>${escapeHtml(note)}</span>
      <span class="top-note">Cairn · 把对话变成成长故事</span>
    </header>
    <div class="timeline">${timeline}</div>
    <section class="cover">
      <p id="cover-date" class="cover-label">${escapeHtml(current?.dateLabel || '')}</p>
      <h1 id="cover-title">${escapeHtml(current?.title || '成长复盘')}</h1>
      <p id="cover-summary">${escapeHtml(current?.summary || '这一次的记录已经整理好了。')}</p>
      <div id="cover-chips" class="chips">${current ? renderChips(current.topics) : ''}</div>
    </section>
    ${scenes || '<p class="empty">还没有可展示的复盘内容。</p>'}
    <footer style="margin-top:26px;text-align:center;color:#9aa2b4;font-size:11px">记录留在这里，随时回来对照自己走过的一段路</footer>
  </main>
</div>
<script>window.__CAIRN_REPORT__ = ${embedJson(payload)};</script>
<script>${interactiveReportScript}</script>
</body>
</html>`
}
