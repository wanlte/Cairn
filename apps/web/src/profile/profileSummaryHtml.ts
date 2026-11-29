import { escapeHtml } from '../reports/interactiveReportHtml'
import type { ProfileSummaryModel, ProfileSummarySection } from './profileSummaryModel'

function renderTags(tags: string[]): string {
  if (!tags.length) return ''
  return `<div class="tags">${tags
    .map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`)
    .join('')}</div>`
}

function renderSection(section: ProfileSummarySection, index: number): string {
  const paragraphs = section.paragraphs
    .map((text) => `<p class="body">${escapeHtml(text)}</p>`)
    .join('')
  const highlight = section.highlight
    ? `<p class="highlight">${escapeHtml(section.highlight)}</p>`
    : ''
  return `
    <section class="card" style="animation-delay:${index * 70}ms">
      <div class="card-head">
        <span class="num">${String(index + 1).padStart(2, '0')}</span>
        <h2>${escapeHtml(section.title)}</h2>
      </div>
      ${paragraphs}
      ${highlight}
      ${renderTags(section.tags || [])}
    </section>`
}

export function renderProfileSummaryHtml(model: ProfileSummaryModel): string {
  const sections = model.sections.map(renderSection).join('')
  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>${escapeHtml(model.headline)}</title>
<style>
  :root {
    --bg: #f7f5f2;
    --card: #ffffff;
    --ink: #332b26;
    --muted: #8b7e72;
    --accent: #b07a4a;
    --accent-soft: #f4e9dd;
    --line: #ece3d9;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    color: var(--ink);
    background:
      radial-gradient(900px 420px at 8% -8%, #fbe9d8 0%, transparent 60%),
      radial-gradient(760px 380px at 96% 12%, #eee7f7 0%, transparent 62%),
      var(--bg);
    font-family: "PingFang SC", "Microsoft YaHei", "Hiragino Sans GB", sans-serif;
    line-height: 1.85;
    -webkit-font-smoothing: antialiased;
  }
  .wrap { max-width: 760px; margin: 0 auto; padding: 52px 22px 60px; }
  .head { position: relative; padding: 8px 4px 24px; }
  .eyebrow {
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 12px; letter-spacing: .18em; color: var(--accent);
    text-transform: uppercase; font-weight: 600;
  }
  .eyebrow::before { content: ""; width: 26px; height: 2px; background: var(--accent); border-radius: 2px; }
  h1 {
    margin: 14px 0 8px; font-size: 34px; line-height: 1.3; font-weight: 600; letter-spacing: -.02em;
    background: linear-gradient(100deg, #3b2f26 10%, #a06a3d 68%, #6e5a94 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .subtitle { margin: 0; color: var(--muted); font-size: 14px; }
  .period {
    display: inline-block; margin-top: 14px; padding: 4px 12px; border-radius: 999px;
    background: rgba(255,255,255,.7); border: 1px solid var(--line);
    font-size: 11px; color: var(--muted);
  }
  .lead {
    margin: 4px 0 16px; padding: 20px 24px; border-radius: 18px;
    background: linear-gradient(135deg, #fffdfb 0%, #fdf5ec 100%);
    border: 1px solid #f0e2d2; box-shadow: 0 10px 30px rgba(112, 78, 48, .07);
    font-size: 15px; color: #4c3f35;
  }
  .lead em {
    font-style: normal; font-weight: 600; color: #8b5a30;
    background: linear-gradient(transparent 64%, #f1d7ba 64%);
  }
  .tags { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 12px; }
  .tag {
    display: inline-block; padding: 3px 11px; border-radius: 999px;
    background: var(--accent-soft); color: #92623a; font-size: 11px; font-weight: 500;
  }
  .card {
    margin-top: 14px; padding: 24px 26px; border-radius: 18px;
    background: var(--card); border: 1px solid rgba(255,255,255,.9);
    box-shadow: 0 8px 26px rgba(90, 62, 40, .06);
    animation: rise .5s ease both; transition: transform .25s ease, box-shadow .25s ease;
  }
  .card:hover { transform: translateY(-2px); box-shadow: 0 14px 32px rgba(90, 62, 40, .1); }
  .card-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 10px; }
  .num { font-size: 12px; font-weight: 700; color: #c9a27e; letter-spacing: .1em; }
  h2 { margin: 0; font-size: 17px; font-weight: 600; color: #3a2f27; }
  .body { margin: 6px 0; font-size: 14px; color: #5b5047; }
  .highlight {
    margin: 12px 0 0; font-size: 14px; font-weight: 600; color: #8b5a30;
    background: linear-gradient(transparent 62%, #f3ddc4 62%); display: inline;
  }
  .pull {
    position: relative; margin: 22px 0 14px; padding: 18px 24px 18px 30px;
    border-left: 3px solid var(--accent); border-radius: 0 14px 14px 0;
    background: #fcf8f4; color: #6d5b4c; font-size: 14px; font-style: italic;
  }
  .pull::before { content: "“"; position: absolute; left: 9px; top: 4px; font-size: 22px; color: #d8b894; }
  .caveat { margin: 16px 4px 0; font-size: 12px; color: #a2958a; }
  footer {
    margin-top: 30px; padding-top: 18px; border-top: 1px solid var(--line);
    text-align: center; font-size: 11px; letter-spacing: .08em; color: #a89b91;
  }
  @keyframes rise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
  @media (max-width: 560px) {
    .wrap { padding: 32px 14px 44px; }
    h1 { font-size: 27px; }
    .card { padding: 20px 18px; }
  }
  @media print {
    body { background: #fff; }
    .card { break-inside: avoid; box-shadow: none; border: 1px solid var(--line); }
    .card:hover { transform: none; }
  }
</style>
</head>
<body>
  <div class="wrap">
    <header class="head">
      <div class="eyebrow">${escapeHtml(model.footer)}</div>
      <h1>${escapeHtml(model.headline)}</h1>
      <p class="subtitle">${escapeHtml(model.subtitle)}</p>
      <span class="period">${escapeHtml(model.period)}</span>
    </header>
    <p class="lead"><em>${escapeHtml(model.digest)}</em></p>
    <main>${sections}</main>
    <aside class="pull">${escapeHtml(model.pullQuote)}</aside>
    <p class="caveat">${escapeHtml(model.caveat)}</p>
    <footer>${escapeHtml(model.footer)}</footer>
  </div>
</body>
</html>`
}
