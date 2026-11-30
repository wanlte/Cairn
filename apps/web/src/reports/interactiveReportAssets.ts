export const interactiveReportStyles = `
:root { color-scheme: light; font-family: 'PingFang SC', 'Microsoft YaHei', system-ui, sans-serif; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: #f7f8fc; color: #172033; line-height: 1.65; }
button { font: inherit; cursor: pointer; }
[hidden] { display: none !important; }
.page { position: relative; min-height: 100vh; padding: 28px 18px 80px; overflow: hidden; }
.glow { position: fixed; width: 380px; height: 380px; border-radius: 50%; filter: blur(110px); opacity: .28; pointer-events: none; z-index: 0; }
.glow.one { left: -180px; top: 40px; background: #4f46e5; }
.glow.two { right: -190px; top: 320px; background: #14b8a6; }
.shell { position: relative; z-index: 1; max-width: 980px; margin: 0 auto; }
.progress-track { position: fixed; left: 0; top: 0; right: 0; height: 4px; background: transparent; z-index: 20; }
.progress-bar { height: 100%; width: 0; background: linear-gradient(90deg, #4f46e5, #14b8a6); transition: width .18s ease; }
.topbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 22px; }
.brand { display: inline-flex; align-items: center; gap: 9px; font-size: 14px; font-weight: 700; color: #4f46e5; }
.brand-mark { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 11px; color: #fff; background: linear-gradient(135deg, #4f46e5, #14b8a6); box-shadow: 0 8px 24px rgba(79,70,229,.24); }
.top-note { padding: 7px 13px; border-radius: 999px; background: rgba(255,255,255,.78); border: 1px solid rgba(255,255,255,.9); color: #667085; font-size: 12px; backdrop-filter: blur(10px); }
.timeline { display: flex; gap: 8px; overflow-x: auto; padding: 4px 2px 12px; margin-bottom: 14px; }
.timeline button { flex: 0 0 auto; border: 1px solid #e4e8f0; background: rgba(255,255,255,.82); color: #667085; border-radius: 999px; padding: 7px 13px; font-size: 12px; transition: all .2s ease; }
.timeline button:hover { border-color: #8b85f6; color: #4f46e5; transform: translateY(-1px); }
.timeline button.active { color: #fff; border-color: transparent; background: linear-gradient(135deg, #4f46e5, #14b8a6); box-shadow: 0 8px 22px rgba(79,70,229,.18); }
.cover { position: relative; overflow: hidden; border-radius: 26px; padding: 34px; background: linear-gradient(135deg, rgba(79,70,229,.96), rgba(20,184,166,.9)); color: #fff; box-shadow: 0 26px 70px rgba(79,70,229,.22); }
.cover:after { content: ''; position: absolute; right: -80px; top: -90px; width: 260px; height: 260px; border-radius: 50%; border: 1px solid rgba(255,255,255,.28); box-shadow: inset 0 0 0 36px rgba(255,255,255,.05); animation: breathe 7s ease-in-out infinite; }
.cover-label { font-size: 12px; letter-spacing: .12em; opacity: .78; }
.cover h1 { margin: 10px 0 8px; font-size: 30px; line-height: 1.25; font-weight: 600; }
.cover p { margin: 0; max-width: 720px; font-size: 14px; opacity: .92; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 20px; }
.chip { padding: 5px 11px; border-radius: 999px; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.24); font-size: 12px; }
.rail { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 20px 0 16px; }
.rail button { text-align: center; padding: 10px 6px; border-radius: 14px; background: rgba(255,255,255,.8); border: 1px solid #eef0f6; color: #667085; font-size: 12px; text-decoration: none; transition: all .2s ease; }
.rail button:hover, .rail button.active { color: #4f46e5; border-color: rgba(79,70,229,.35); box-shadow: 0 10px 28px rgba(79,70,229,.1); transform: translateY(-2px); }
.report-scene { display: none; }
.report-scene.active { display: block; }
.chapter { scroll-margin-top: 20px; margin-top: 18px; border-radius: 22px; padding: 24px; background: rgba(255,255,255,.88); border: 1px solid rgba(255,255,255,.92); box-shadow: 0 18px 48px rgba(23,32,51,.07); backdrop-filter: blur(12px); }
.chapter-head { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-bottom: 16px; }
.chapter h2 { margin: 0; font-size: 17px; font-weight: 600; }
.chapter-head span { font-size: 12px; color: #9aa2b4; }
.reveal { opacity: 0; transform: translateY(16px); transition: opacity .6s ease, transform .6s ease; }
.reveal.is-visible { opacity: 1; transform: none; }
.card-grid { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 12px; }
.event-card { position: relative; border-radius: 16px; padding: 16px; background: #fcfdff; border: 1px solid #eef0f6; transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
.event-card:hover { transform: translateY(-4px); border-color: rgba(79,70,229,.3); box-shadow: 0 16px 38px rgba(79,70,229,.12); }
.event-card h3 { margin: 0 0 10px; font-size: 14px; line-height: 1.5; }
.event-row { margin-top: 7px; font-size: 12px; color: #667085; }
.event-row strong { display: block; color: #9aa2b4; font-size: 11px; margin-bottom: 2px; }
.topic-filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
.topic-filters button { border: 1px solid #e4e8f0; background: #fff; color: #667085; border-radius: 999px; padding: 6px 12px; font-size: 12px; transition: all .18s ease; }
.topic-filters button:hover { color: #4f46e5; border-color: #8b85f6; }
.topic-filters button.active { color: #fff; background: #4f46e5; border-color: #4f46e5; }
.bar-row { display: flex; align-items: center; gap: 10px; margin: 9px 0; font-size: 12px; color: #5b6478; }
.bar-label { width: 96px; flex: 0 0 auto; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bar-track { flex: 1; height: 8px; border-radius: 999px; background: #eef0f6; overflow: hidden; }
.bar-fill { height: 100%; border-radius: inherit; background: linear-gradient(90deg, #4f46e5, #14b8a6); }
.bar-count { width: 42px; flex: 0 0 auto; text-align: right; color: #9aa2b4; }
.compare-tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
.compare-tabs button { border: 1px solid #e4e8f0; background: #fff; color: #667085; border-radius: 999px; padding: 6px 12px; font-size: 12px; }
.compare-tabs button.active { color: #0f766e; border-color: rgba(15,118,110,.4); background: #e7f6f3; }
.compare-card { display: grid; grid-template-columns: 1fr 34px 1fr; align-items: center; gap: 10px; }
.compare-side { min-height: 96px; padding: 14px; border-radius: 14px; background: #f8fafc; font-size: 13px; color: #5b6478; }
.compare-side.after { background: #eef0ff; color: #4f46e5; }
.compare-arrow { text-align: center; font-size: 20px; color: #14b8a6; }
.action-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 10px; font-size: 12px; color: #667085; }
.action-list { display: grid; gap: 10px; }
.action-item { display: flex; align-items: flex-start; gap: 12px; border-radius: 14px; padding: 13px; background: #fcfdff; border: 1px solid #eef0f6; }
.action-item.done { background: #f0fbf8; border-color: rgba(15,118,110,.2); }
.action-check { border: 1px solid #cfd5e3; background: #fff; color: #0f766e; border-radius: 9px; width: 26px; height: 26px; flex: 0 0 auto; font-size: 13px; }
.action-item.done .action-check { border-color: #0f766e; }
.action-body { flex: 1; min-width: 0; }
.action-body p { margin: 0; font-size: 13px; }
.action-body small { display: block; margin-top: 4px; color: #9aa2b4; font-size: 11px; }
.badges { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.badge { padding: 5px 10px; border-radius: 999px; font-size: 11px; background: #f1f4f9; color: #9aa2b4; }
.badge.on { background: #e7f6f3; color: #0f766e; }
.empty { color: #9aa2b4; font-size: 13px; padding: 18px; text-align: center; border: 1px dashed #dfe3ee; border-radius: 14px; }
.offline-note { margin-top: 10px; font-size: 11px; color: #b45309; }
@keyframes breathe { 0%,100% { transform: scale(1); } 50% { transform: scale(1.08); } }
@media (max-width: 720px) {
  .page { padding: 18px 12px 60px; }
  .cover { padding: 24px 20px; }
  .cover h1 { font-size: 24px; }
  .rail { grid-template-columns: repeat(2,1fr); }
  .chapter { padding: 18px 16px; }
  .card-grid { grid-template-columns: 1fr; }
  .compare-card { grid-template-columns: 1fr; }
  .compare-arrow { transform: rotate(90deg); }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *:before, *:after { animation-duration: .01ms !important; transition-duration: .01ms !important; }
  .reveal { opacity: 1 !important; transform: none !important; }
}
`

export const interactiveReportScript = `
(function () {
  var data = window.__CAIRN_REPORT__ || {};
  var reports = data.reports || [];
  var currentId = data.currentId;
  var mode = data.mode || 'app';
  var inFrame = window.parent !== window;
  function post(type, payload) {
    if (!inFrame) return;
    var message = { source: 'cairn-interactive-report', type: type };
    for (var key in payload) message[key] = payload[key];
    window.parent.postMessage(message, '*');
  }
  function all(selector, root) { return Array.prototype.slice.call((root || document).querySelectorAll(selector)); }
  function byId(id) { return document.getElementById(id); }
  function reportOf(id) {
    for (var i = 0; i < reports.length; i++) if (reports[i].id === Number(id)) return reports[i];
    return reports[0] || null;
  }
  function actionOf(report, id) {
    if (!report) return null;
    for (var i = 0; i < report.actions.length; i++) if (report.actions[i].id === Number(id)) return report.actions[i];
    return null;
  }
  function setHeight() { post('cairn:height', { height: document.documentElement.scrollHeight }); }
  function setReport(id) {
    var report = reportOf(id);
    if (!report) return;
    all('.report-scene').forEach(function (scene) { scene.classList.toggle('active', scene.getAttribute('data-report-id') === String(report.id)); });
    all('[data-report-switch]').forEach(function (button) { button.classList.toggle('active', button.getAttribute('data-report-switch') === String(report.id)); });
    byId('cover-title').textContent = report.title;
    byId('cover-summary').textContent = report.summary;
    byId('cover-date').textContent = report.dateLabel;
    var chips = byId('cover-chips');
    chips.innerHTML = '';
    report.topics.slice(0, 5).forEach(function (topic) {
      var chip = document.createElement('span');
      chip.className = 'chip';
      chip.textContent = topic.label + ' · ' + topic.count;
      chips.appendChild(chip);
    });
    var scene = document.querySelector('.report-scene[data-report-id="' + report.id + '"]');
    var firstFilter = scene && scene.querySelector('[data-topic-button]');
    if (firstFilter) filterTopic('全部', firstFilter);
    revealInScene(scene);
    updateActions(report.id);
    setHeight();
  }
  function filterTopic(label, button) {
    all('[data-topic-button]').forEach(function (item) { item.classList.toggle('active', item === button); });
    all('.event-card').forEach(function (card) {
      var topics = card.getAttribute('data-topics') || '';
      var visible = label === '全部' || topics.indexOf(label) >= 0;
      card.style.display = visible ? '' : 'none';
    });
    setHeight();
  }
  function updateActions(reportId) {
    var report = reportOf(reportId);
    if (!report || !report.actions.length) return;
    var done = report.actions.filter(function (item) { return item.status === 'VERIFIED'; }).length;
    var percent = Math.round((done / report.actions.length) * 100);
    byId('action-progress-' + report.id).style.width = percent + '%';
    byId('action-count-' + report.id).textContent = '已完成 ' + done + ' / ' + report.actions.length;
    var badges = [['开始行动', report.actions.length > 0], ['持续跟进', done >= 1], ['完成闭环', done === report.actions.length]];
    badges.forEach(function (entry, index) { byId('badge-' + report.id + '-' + index).classList.toggle('on', Boolean(entry[1])); });
  }
  function selectCompare(tab) {
    var reportId = tab.getAttribute('data-report-compare');
    var index = tab.getAttribute('data-compare-tab');
    all('[data-compare-tab][data-report-compare="' + reportId + '"]').forEach(function (item) { item.classList.toggle('active', item === tab); });
    all('[data-compare-card][data-compare-report="' + reportId + '"]').forEach(function (card) { card.hidden = card.getAttribute('data-compare-card') !== index; });
    setHeight();
  }
  function syncActionButton(button, status) {
    var done = status === 'VERIFIED';
    button.textContent = done ? '✓' : '○';
    button.setAttribute('aria-pressed', done ? 'true' : 'false');
    button.setAttribute('aria-label', done ? '已完成，点击撤销' : '标记完成');
    var card = button.closest('.action-item');
    if (card) card.classList.toggle('done', done);
  }
  function revealInScene(scene) {
    if (!scene) return;
    all('.reveal', scene).forEach(function (item) { item.classList.add('is-visible'); });
  }
  function initReveal() {
    var elements = all('.reveal');
    if (!('IntersectionObserver' in window)) {
      elements.forEach(function (item) { item.classList.add('is-visible'); });
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); }
      });
    }, { threshold: 0.12 });
    elements.forEach(function (item) { observer.observe(item); });
    var activeScene = document.querySelector('.report-scene.active');
    if (activeScene) revealInScene(activeScene);
  }
  function initChapters() {
    if (!('IntersectionObserver' in window)) return;
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        all('[data-chapter-link]').forEach(function (link) { link.classList.toggle('active', link.getAttribute('data-chapter-link') === entry.target.id); });
      });
    }, { rootMargin: '-15% 0px -70% 0px' });
    all('.chapter').forEach(function (chapter) { observer.observe(chapter); });
  }
  function onClick(event) {
    var target = event.target;
    var chapterLink = target.closest('[data-chapter-link]');
    if (chapterLink) { activateChapter(chapterLink); return; }
    var topicButton = target.closest('[data-topic-button]');
    if (topicButton) { filterTopic(topicButton.getAttribute('data-topic-button'), topicButton); return; }
    var switchButton = target.closest('[data-report-switch]');
    if (switchButton) { setReport(switchButton.getAttribute('data-report-switch')); return; }
    var compareTab = target.closest('[data-compare-tab]');
    if (compareTab) { selectCompare(compareTab); return; }
    var actionButton = target.closest('[data-action-toggle]');
    if (actionButton) {
      var report = reportOf(actionButton.getAttribute('data-report-id'));
      var action = actionOf(report, actionButton.getAttribute('data-action-id'));
      if (!action) return;
      var next = action.status === 'VERIFIED' ? 'PENDING' : 'VERIFIED';
      action.status = next;
      syncActionButton(actionButton, next);
      updateActions(report.id);
      if (mode === 'app') post('cairn:action-toggle', { actionId: action.id, reportId: report.id, status: next });
      else byId('offline-note-' + report.id).hidden = false;
    }
  }
  function onMessage(event) {
    var message = event.data;
    if (!message || message.source !== 'cairn-parent' || message.type !== 'cairn:action-state') return;
    var report = reportOf(message.reportId);
    var action = actionOf(report, message.actionId);
    if (!action) return;
    action.status = message.status;
    all('[data-action-toggle]').forEach(function (button) {
      if (Number(button.getAttribute('data-action-id')) === Number(message.actionId)) syncActionButton(button, message.status);
    });
    updateActions(report.id);
  }
  function onScroll() {
    var scrollable = document.documentElement.scrollHeight - window.innerHeight;
    var percent = scrollable > 0 ? Math.min(100, Math.round((window.scrollY / scrollable) * 100)) : 100;
    byId('progress-bar').style.width = percent + '%';
  }
  function activateChapter(link) {
    var id = link.getAttribute('data-chapter-link');
    var scene = link.closest('.report-scene');
    var chapter = scene && byId(id);
    if (!chapter) return;
    all('[data-chapter-link]').forEach(function (item) { item.classList.toggle('active', item === link); });
    revealInScene(scene);
    chapter.classList.add('is-visible');
    chapter.scrollIntoView({ behavior: 'smooth', block: 'start' });
    setHeight();
  }
  document.addEventListener('click', onClick);
  window.addEventListener('message', onMessage);
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', setHeight);
  if ('ResizeObserver' in window) new ResizeObserver(setHeight).observe(document.body);
  initReveal();
  initChapters();
  setReport(currentId);
  onScroll();
})()
`
