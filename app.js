(() => {
  'use strict';
  const paths = {
    panel: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    home: '<path d="m3 10 9-7 9 7v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 21v-8h6v8"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18M8 15h2M14 15h2"/>',
    route: '<circle cx="6" cy="5" r="2"/><circle cx="18" cy="19" r="2"/><path d="M6 7v6a3 3 0 0 0 3 3h6a3 3 0 0 0 0-6H12M18 17v-3"/>',
    book: '<path d="M12 5a8 8 0 0 0-9-1v15a8 8 0 0 1 9 1 8 8 0 0 1 9-1V4a8 8 0 0 0-9 1zM12 5v15"/>',
    notes: '<path d="M14 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-9M8 16l2-5L19 2l3 3-9 9z"/>',
    search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
    moon: '<path d="M21 13a9 9 0 1 1-10-10 7 7 0 0 0 10 10z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"/>',
    arrow: '<path d="M5 12h14m-5-5 5 5-5 5"/>',
    back: '<path d="M19 12H5m5-5-5 5 5 5"/>',
    external: '<path d="M15 3h6v6M10 14 21 3M21 14v5a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    code: '<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-3-15-2 18"/>',
    check: '<path d="m5 12 4 4L19 6"/>',
    download: '<path d="M12 3v12m-5-5 5 5 5-5M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
    copy: '<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H3v13h5"/>',
    close: '<path d="m6 6 12 12M6 18 18 6"/>',
    file: '<path d="M14 2H5a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V8zM14 2v6h7M7 13h10M7 17h6"/>',
    chevron: '<path d="m9 5 7 7-7 7"/>',
    refresh: '<path d="M20 7v5h-5M4 17v-5h5M6 5a8 8 0 0 1 14 7M18 19A8 8 0 0 1 4 12"/>',
    sparkle: '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5z"/>'
  };
  const icon = name => `<svg viewBox="0 0 24 24" aria-hidden="true">${paths[name] || paths.book}</svg>`;
  const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const $ = id => document.getElementById(id);
  let data = window.LEARNING_DATA;
  const pages = data.pages === true;
  const key = pages ? `ai-fullstack-learning-pages:${location.pathname.replace(/index\.html$/, '')}` : 'ai-fullstack-learning-v1';
  let records = {};
  let connected = false;
  let routeFilter = '全部';
  let resourceFilter = '全部';
  let month = data.today.slice(0, 7);
  let observer;
  let toastTimer;
  let autoSaveTimer;
  const readStorage = () => { try { return JSON.parse(localStorage.getItem(key) || '{}'); } catch { return {}; } };
  records = readStorage();
  const store = () => { try { localStorage.setItem(key, JSON.stringify(records)); } catch { toast('浏览器存储不可用，请导出反馈备份。'); } };
  const theme = (() => { try { return localStorage.getItem('learning-theme') || 'light'; } catch { return 'light'; } })();
  document.documentElement.dataset.theme = theme;
  function today() {
    return new Intl.DateTimeFormat('en-CA', {timeZone:'Asia/Shanghai', year:'numeric', month:'2-digit', day:'2-digit'}).format(new Date());
  }
  data.today = today();
  const dateParts = date => date.split('-').map(Number);
  const monthDay = date => { const [,m,d] = dateParts(date); return `${m} 月 ${d} 日`; };
  const weekDay = date => ['周日','周一','周二','周三','周四','周五','周六'][new Date(date + 'T12:00:00+08:00').getUTCDay()];
  const fullDate = date => `${dateParts(date)[0]} 年 ${monthDay(date)} · ${weekDay(date)}`;
  const latest = () => [...data.courses].reverse().find(c => c.provided);
  const courseByDate = date => date === 'latest' ? latest() : data.courses.find(c => c.date === date);
  const trackClass = track => ({'全栈工程':'track-engineering','视觉设计':'track-design','模型原理':'track-model','Agent 工程':'track-agent'}[track] || 'neutral');
  const trackBadge = track => `<span class="badge ${trackClass(track)}">${escape(track)}</span>`;
  function status(course) {
    if (course.passed_review === true) return {label:'已通过检查', class:'green'};
    if (records[course.date]?.completed || course.learner_completed === true) return {label:'已完成 · 待检查', class:'blue'};
    return course.provided ? {label:'课程已提供', class:'green'} : {label:'学习计划', class:''};
  }
  const statusBadge = course => { const s = status(course); return `<span class="badge ${s.class}">${s.label}</span>`; };
  function getRecord(date) {
    return records[date] || {date, checked:[], feedback:'', notes:'', minutes:'', completed:false};
  }
  function toast(message) {
    $('toast').textContent = message;
    $('toast').classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $('toast').classList.remove('visible'), 3500);
  }
  function nav() {
    const current = parseRoute().page;
    const active = current === 'lesson' ? 'home' : current;
    const items = [['home','home','今日学习'],['calendar','calendar','学习日历'],['roadmap','route','成长路线'],['resources','book','参考资料'],['records','notes','学习记录']];
    $('primary-nav').innerHTML = items.map(([id, glyph, label]) => `<a class="nav-link ${active === id ? 'active' : ''}" href="#${id}" ${active === id ? 'aria-current="page"' : ''}>${icon(glyph)}<span>${label}</span>${id === 'records' ? `<span class="nav-count">${Object.values(records).filter(r => r.feedback || r.notes).length || ''}</span>` : ''}</a>`).join('');
    $('recent-courses').innerHTML = [...data.courses].reverse().filter(c => c.provided).slice(0, 5).map(c => `<a href="#lesson/${c.date}" class="recent-link ${location.hash.includes(c.date) ? 'active' : ''}"><small>${monthDay(c.date)}</small>${escape(c.topic)}</a>`).join('') || '<p class="status-empty">课程准备中</p>';
    $('upcoming-sidebar').innerHTML = data.courses.filter(c => !c.provided && c.date >= data.today).slice(0, 2).map(c => `<a class="recent-link" href="#lesson/${c.date}"><small>${monthDay(c.date)} · ${escape(c.track)}</small>${escape(c.topic)}</a>`).join('');
    $('stage-label').textContent = data.stage;
    $('start-session').innerHTML = `${icon('plus')}<span>开始今天的学习</span>`;
    $('start-session').href = latest() ? `#lesson/${latest().date}` : '#calendar';
  }
  function dayCard(course) {
    return `<a href="#lesson/${course.date}" class="day-card ${course.date === data.today ? 'selected' : ''}"><div class="day-top"><span>${weekDay(course.date)}</span>${course.date === data.today ? '<span class="day-today">今天</span>' : ''}</div><span class="day-number">${dateParts(course.date)[2]}</span><strong style="margin-top:11px">${escape(course.topic)}</strong><span class="day-status ${course.provided ? 'provided' : ''}"><i></i>${course.provided ? '可开始学习' : '计划 · 60 分钟'}</span></a>`;
  }
  function homePage() {
    const course = data.courses.find(c => c.date === data.today && c.provided) || latest();
    const completed = data.courses.filter(c => records[c.date]?.completed || c.learner_completed === true).length;
    const verified = data.courses.filter(c => c.passed_review === true).length;
    const upcoming = data.courses.find(c => !c.provided && c.date >= data.today);
    const start = data.courses[0]?.date || data.today;
    const weekIndex = Math.max(0, Math.floor((new Date(data.today + 'T12:00:00Z') - new Date(start + 'T12:00:00Z')) / (7*86400000)));
    const weekStart = new Date(new Date(start + 'T12:00:00Z').getTime() + weekIndex*7*86400000).toISOString().slice(0,10);
    const weekEnd = new Date(new Date(weekStart + 'T12:00:00Z').getTime() + 7*86400000).toISOString().slice(0,10);
    const weekCourses = data.courses.filter(c => c.date >= weekStart && c.date < weekEnd);
    if (!course) return `<div class="page"><div class="page-header"><h1>从今天开始，学懂一点。</h1><p>完整课程准备好后，会在这里按日期展示。</p></div><a class="button" href="#calendar">查看学习计划</a></div>`;
    return `<div class="page">
      <div class="home-header"><div class="today-label">${icon('calendar')}<span>${fullDate(data.today)}</span></div><h1>读懂系统，独立交付软件。</h1><p>每天一个明确主题。理解原理，动手修改，再用成果检查自己。</p></div>
      <div class="home-grid"><article class="lesson-card"><div class="card-top">${trackBadge(course.track)}${statusBadge(course)}<span class="card-number">${course.date === data.today ? '今天的课程' : monthDay(course.date)}</span></div><h2>${escape(course.topic)}</h2><p>${escape(course.summary)}</p><div class="lesson-meta"><span>${icon('clock')}核心 ${course.core} 分钟</span><span>${icon('code')}${course.date === '2026-11-12' ? 'Python 小型实践' : '主题实践'}</span><span>可选 +${course.optional} 分钟</span></div><div class="mini-flow"><span>理解目标</span><i>→</i><span>动手练习</span><i>→</i><span>验证成果</span></div><div class="lesson-card-bottom"><a class="button primary" href="#lesson/${course.date}">开始学习${icon('arrow')}</a><a class="text-link" href="#lesson/${course.date}?tab=tasks">查看今日练习${icon('chevron')}</a></div></article>
      <aside class="stage-card"><span class="eyebrow">你现在的位置</span><h3>${escape(data.stage)}</h3><p>先利用已有的编程经验，检查代码阅读、前端与数据库、数学基础，再决定学习深度。</p><div class="stage-metrics"><div><strong>${completed}</strong><span>已完成课程</span></div><div><strong>${verified}</strong><span>已通过检查</span></div></div><a class="text-link" href="#roadmap">查看成长路线${icon('arrow')}</a></aside></div>
      <section><div class="section-heading"><h2>这一周，逐步积累<small>第 ${weekIndex+1} 周</small></h2><a href="#calendar" class="text-link">全部日程${icon('chevron')}</a></div><div class="week-grid">${weekCourses.map(dayCard).join('')}</div>${weekCourses.length ? '' : '<p class="muted" style="font-size:12px">这一周的计划会随课程加入，你可以先复习已提供的内容。</p>'}</section>
      <div class="home-next">${icon('notes')}<div><p>把你的理解和成果留下来。</p><small>完成反馈用于调整后续课程，勾选练习不会自动代表掌握。</small></div><a class="text-link" href="#lesson/${course.date}?tab=feedback">写学习反馈${icon('arrow')}</a></div>
      ${upcoming ? `<p class="eyebrow" style="margin:19px 2px 0">下一次：${monthDay(upcoming.date)} · ${escape(upcoming.topic)}。具体课程会根据你的反馈调整。</p>` : ''}
    </div>`;
  }
  const filters = ['全部','全栈工程','视觉设计','模型原理','Agent 工程','综合复习'];
  function filterBar(selected, type) {
    return `<div class="filter-bar" aria-label="筛选学习方向">${filters.map(t => `<button class="filter-button ${t === selected ? 'active' : ''}" data-filter="${t}" data-type="${type}" aria-pressed="${t === selected}">${t}</button>`).join('')}</div>`;
  }
  function courseRow(c) {
    return `<a class="course-row" href="#lesson/${c.date}"><div class="course-date"><strong>${dateParts(c.date)[2]}</strong>${dateParts(c.date)[1]} 月 · ${weekDay(c.date)}</div><div class="course-row-main"><h3>${escape(c.topic)}</h3><p>${escape(c.summary)}</p></div>${statusBadge(c)}${icon('chevron')}</a>`;
  }
  function calendarPage() {
    const [year, mon] = month.split('-').map(Number);
    const first = new Date(Date.UTC(year, mon - 1, 1));
    const offset = (first.getUTCDay() + 6) % 7;
    const days = new Date(Date.UTC(year, mon, 0)).getUTCDate();
    const count = Math.ceil((offset + days) / 7) * 7;
    const cells = [];
    for (let i = 0; i < count; i++) {
      const d = new Date(Date.UTC(year, mon - 1, i - offset + 1));
      const date = d.toISOString().slice(0,10);
      const c = data.courses.find(c => c.date === date && (routeFilter === '全部' || c.track === routeFilter));
      const outside = d.getUTCMonth() !== mon - 1;
      const inner = `<span class="date-num">${d.getUTCDate()}</span>${c ? `<span class="cell-title">${escape(c.topic)}</span>${trackBadge(c.track)}` : ''}`;
      cells.push(c ? `<a href="#lesson/${date}" class="month-cell has-course ${date === data.today ? 'today' : ''}">${inner}</a>` : `<div class="month-cell ${outside ? 'outside' : ''} ${date === data.today ? 'today' : ''}">${inner}</div>`);
    }
    const courses = data.courses.filter(c => c.date.startsWith(month) && (routeFilter === '全部' || c.track === routeFilter));
    return `<div class="page"><div class="page-header"><div class="eyebrow">按日期找到学习内容</div><h1>学习日历</h1><p>完整课程可以直接开始。计划日期保留主题和交付目标，等待当天课程准备。</p></div><div class="calendar-controls">${filterBar(routeFilter, 'calendar')}<div class="month-control"><button class="icon-button" id="prev-month" aria-label="上个月">${icon('back')}</button><span>${year} 年 ${mon} 月</span><button class="icon-button" id="next-month" aria-label="下个月">${icon('arrow')}</button><button class="button small" id="current-month">本月</button></div></div><div class="month-grid">${['周一','周二','周三','周四','周五','周六','周日'].map(d => `<div class="month-day-header">${d}</div>`).join('')}${cells.join('')}</div><div class="calendar-legend"><span><i class="tiny-dot"></i>课程已提供，可直接学习</span><span>学习计划在课程准备后更新</span><span>核心 60 分钟 · 可选 60 分钟</span></div><section class="calendar-list"><div class="section-heading"><h2>本月课程与计划<small>${courses.length} 项</small></h2></div>${courses.length ? courses.map(courseRow).join('') : '<div class="empty-state"><p>这个月份或方向暂时没有安排。</p></div>'}</section></div>`;
  }
  function planPage(course) {
    return `<div class="page lesson-page"><a class="text-link back-link" href="#calendar">${icon('back')}返回学习日历</a><div class="lesson-header"><div class="card-top">${trackBadge(course.track)}${statusBadge(course)}</div><h1>${escape(course.topic)}</h1><p>${fullDate(course.date)} · 第 1 周</p></div><div class="plan-placeholder"><div class="plan-icon">${icon('calendar')}</div><h2>这一天保留为学习计划</h2><p>${escape(course.summary)}完整讲解、示例与练习会在课程准备后展示，并根据你的学习反馈调整。</p><div class="plan-info"><small>计划交付</small>${escape(course.deliverable)}<div class="lesson-meta" style="margin-top:14px"><span>${icon('clock')}核心 ${course.core} 分钟</span><span>可选 ${course.optional} 分钟</span></div></div><a class="button primary" href="#lesson/latest">先学习已提供的课程${icon('arrow')}</a></div></div>`;
  }
  function sectionMarkup(section) {
    return `<section id="${section.id}"><h2>${escape(section.title)}</h2>${section.html}</section>`;
  }
  function materialsPage(course) {
    const descriptions = {'app.py':'程序入口、对象连接、终端交互','service.py':'标题清理、业务规则与存储调用','repository.py':'内存存储、编号分配与数据读取', ...course.file_descriptions};
    const introduction = course.materials_intro || '下载完整练习包，在 IDE 中打开 starter 目录。运行步骤和预期结果见讲解。';
    const note = course.materials_note || '运行步骤、所需环境和初始检查状态见当天课程。修改后请对照完成标准验证。';
    return `<div class="tab-content"><h2>可运行的示例与材料</h2><p class="muted" style="font-size:12px">${escape(introduction)}</p><a class="button primary" href="${course.download_url}" download>${icon('download')}下载完整练习包</a><div style="margin-top:20px">${course.files.map(f => `<div class="file-row">${icon('code')}<div><strong>${escape(f.name)}</strong><small>${escape(descriptions[f.name] || '当天练习材料')}</small></div>${f.preview ? `<a class="button small" href="${escape(f.href)}" target="_blank" rel="noopener noreferrer">${escape(course.preview_label || '打开排版对照')}</a>` : ''}<a class="button small" href="${escape(f.href)}" download>下载${icon('download')}</a></div>`).join('')}<div class="file-row">${icon('file')}<div><strong>完整课程 Markdown</strong><small>保留原始讲解、代码、表格与参考链接</small></div><a class="button small" href="${course.markdown_url}" download>下载${icon('download')}</a></div></div><div class="callout" style="margin-top:24px">${escape(note)}</div></div>`;
  }
  function tasksPage(course) {
    const record = getRecord(course.date);
    const checked = record.checked || [];
    const instruction = course.sections.find(s => s.title.includes('独立增加'));
    return `<div class="tab-content"><h2>把理解变成可检查的成果</h2><div class="callout">先预测修改位置，再动手实现。勾选表示你已完成这项练习，导师检查会根据解释、代码和验证结果另行记录。</div><div class="task-progress"><span>今日成果清单</span><span id="task-count">${checked.length} / ${course.exercises.length}</span></div><div class="progress-bar"><div class="progress-fill" id="task-fill" style="width:${100 * checked.length / Math.max(course.exercises.length,1)}%"></div></div><div class="task-list">${course.exercises.map((t, i) => `<label class="task-item"><input type="checkbox" data-task="${i}" ${checked.includes(i) ? 'checked' : ''}><span>${escape(t)}</span></label>`).join('')}</div><p class="form-hint" id="task-save-status">${connected ? '清单保存在浏览器；点击保存后写入本机学习记录。' : '清单保存在当前浏览器。'}</p><div class="form-actions"><button class="button" id="save-tasks">${icon('check')}保存练习进度</button><a class="button primary" href="#lesson/${course.date}?tab=feedback">${pages ? '写学习反馈' : '提交成果反馈'}${icon('arrow')}</a></div>${instruction ? `<div class="lesson-article" style="margin-top:35px">${sectionMarkup(instruction)}</div>` : ''}</div>`;
  }
  function feedbackPage(course) {
    const record = getRecord(course.date);
    const ready = record.checked?.length === course.exercises.length && record.feedback?.trim();
    return `<div class="tab-content"><h2>留下今天的理解与成果</h2><div class="callout">反馈可包括诊断回答、关系图、修改代码、检查结果和卡住的位置。${connected ? '保存后写回本机学习记录，供后续课程读取。' : '反馈保存在当前浏览器。需要导师检查时，请导出后发到聊天。'}</div><form class="feedback-form" id="feedback-form"><div class="form-field"><label for="feedback-text">成果与理解</label><textarea id="feedback-text" placeholder="我认为模块这样分工是因为……&#10;我修改了……，验证结果是……&#10;理解检查题的回答……&#10;我还不理解……">${escape(record.feedback)}</textarea><div class="form-hint">可以直接粘贴代码、错误输出和检查结果。未完成的部分也可以如实反馈。</div></div><div class="form-field"><label for="notes-text">随手笔记</label><textarea class="notes" id="notes-text" placeholder="先记下想法、问题或下次要检查的地方。">${escape(record.notes)}</textarea></div><div class="form-field"><label for="study-minutes">实际学习时长</label><input id="study-minutes" type="number" min="0" max="1440" placeholder="分钟" value="${escape(record.minutes)}"></div><div class="form-actions"><button class="button primary" type="submit">${icon('check')}保存学习反馈</button><button class="button" type="button" id="export-feedback">${icon('download')}导出 Markdown</button><span class="form-status" id="feedback-status">${record.saved_at ? '上次保存：' + new Date(record.saved_at).toLocaleString('zh-CN') : '尚未保存'}</span></div><div class="feedback-divider"><button class="button" type="button" id="mark-complete" ${!ready ? 'disabled' : ''}>${icon('check')}${pages ? '在本浏览器标记完成' : '报告今天的练习已完成'}</button><p class="completion-note" id="completion-note">${pages ? (record.completed ? '已在本浏览器标记完成。' : '勾选全部练习并填写成果后可以标记完成。') : (record.completed ? '已报告完成，等待导师检查。' : '勾选全部练习并填写成果后可以报告完成；通过检查由导师根据成果记录。')}</p></div></form></div>`;
  }
  function referencesPage(course) {
    const source = course.sections.find(s => s.title.includes('资料只读') || s.title.includes('参考资料'));
    const verification = course.sections.find(s => s.title.includes('示例验证'));
    return `<div class="tab-content lesson-article">${source ? sectionMarkup(source) : '<h2>当天资料</h2><p>资料见课程讲解。</p>'}${verification ? sectionMarkup(verification) : ''}</div>`;
  }
  function lessonPage(course, tab) {
    if (!course.provided) return planPage(course);
    const tabs = [['reading','课程讲解'],['tasks','今日练习'],['materials','示例与材料'],['references','参考资料'],['feedback','学习反馈']];
    if (!tabs.some(([id]) => id === tab)) tab = 'reading';
    let body;
    if (tab === 'reading') body = `<div class="lesson-layout"><article class="lesson-article">${course.sections.map(sectionMarkup).join('')}</article><aside class="lesson-toc" aria-label="本课目录"><div class="toc-title">本课目录</div><nav class="toc-links">${course.sections.map(s => `<a class="toc-link" href="#${s.id}" data-section="${s.id}">${escape(s.title)}</a>`).join('')}</nav><div class="toc-download"><a href="${course.download_url}" download>${icon('download')}下载练习包</a><a href="#lesson/${course.date}?tab=feedback">${icon('notes')}写学习反馈</a></div></aside></div>`;
    else if (tab === 'tasks') body = tasksPage(course);
    else if (tab === 'materials') body = materialsPage(course);
    else if (tab === 'references') body = referencesPage(course);
    else body = feedbackPage(course);
    return `<div class="page lesson-page"><a class="text-link back-link" href="#home">${icon('back')}返回今日学习</a><header class="lesson-header"><div class="card-top">${trackBadge(course.track)}${statusBadge(course)}</div><h1>${escape(course.topic)}</h1><p>${escape(course.summary)}</p><div class="lesson-meta"><span>${icon('calendar')}${fullDate(course.date)}</span><span>${icon('clock')}核心 ${course.core} 分钟 · 可选 ${course.optional} 分钟</span><span>${escape(data.stage)}阶段</span></div></header><nav class="lesson-tabs" aria-label="课程内容">${tabs.map(([id,label]) => `<a class="lesson-tab ${tab === id ? 'active' : ''}" ${tab === id ? 'aria-current="page"' : ''} href="#lesson/${course.date}?tab=${id}">${label}</a>`).join('')}</nav>${body}</div>`;
  }
  function roadmapPage() {
    return `<div class="page"><div class="page-header"><div class="eyebrow">把每天的练习连成完整能力</div><h1>成长路线</h1><p>从已有编程经验出发，逐步独立理解、设计、实现和验证软件。</p></div><div class="roadmap-intro">阶段周期是按每天 1–2 小时拟定的起始估计，会根据实际成果调整。视觉设计和模型基础从首周开始穿插学习。主工程路线保持 TypeScript 全栈的连贯性，Go 随后通过实际问题比较引入。</div><div class="stage-list">${data.stages.map((s,i) => `<section class="roadmap-stage ${i === 0 ? 'current' : ''}"><span class="stage-index">${String(i+1).padStart(2,'0')}</span><div class="roadmap-stage-main"><span class="stage-duration">暂估 ${s.duration}</span><h2>${escape(s.title)}${i===0 ? '<span class="badge green">当前阶段</span>' : ''}</h2><p>${escape(s.topics)}</p><div class="stage-evidence"><small>用这些成果判断能力</small>${escape(s.evidence)}</div></div></section>`).join('')}</div><div class="roadmap-intro">课程已提供、练习已完成、通过检查分别记录。进度来自你能否解释代码、独立修改、定位故障和验证方案。</div></div>`;
  }
  function resourcesPage() {
    const resources = data.resources.filter(r => resourceFilter === '全部' || r.track === resourceFilter);
    return `<div class="page"><div class="page-header"><div class="eyebrow">少量、可靠、读得有方向</div><h1>参考资料</h1><p>优先读当天课程，再用资料补充机制与操作。每份资料都说明适合读什么。</p></div><div style="margin-bottom:22px">${filterBar(resourceFilter, 'resources')}</div><div class="resources-grid">${resources.map(r => `<article class="resource-card"><div class="resource-top">${trackBadge(r.track)}<span>${escape(r.type)}</span></div><h2>${escape(r.title)}</h2><p>${escape(r.description)}</p><div class="resource-bottom"><span>${r.lesson_date ? monthDay(r.lesson_date) + '课程' : '补充阅读'}</span><a class="text-link" href="${escape(r.url)}" target="_blank" rel="noopener noreferrer">打开资料${icon('external')}</a></div></article>`).join('')}</div>${resources.length ? '' : '<div class="empty-state"><p>这个方向的资料会随课程加入。</p></div>'}<details class="source-details"><summary>网站设计参考与资料核对</summary><p>本网站参考 ChatGPT 与 Gemini 的导航方式，自行设计课程阅读和练习反馈。核对日期为 2026 年 11 月 12 日。</p><ul>${data.sources.map(s => `<li><a href="${escape(s.url)}" target="_blank" rel="noopener noreferrer">${escape(s.title)}</a>：${escape(s.description)}</li>`).join('')}</ul></details></div>`;
  }
  function recordsPage() {
    const saved = Object.values(records).filter(r => r.feedback?.trim() || r.notes?.trim() || r.checked?.length).sort((a,b) => b.date.localeCompare(a.date));
    const completed = data.courses.filter(c => records[c.date]?.completed || c.learner_completed).length;
    return `<div class="page"><div class="page-header"><div class="eyebrow">记录过程，用证据检查理解</div><h1>学习记录</h1><p>完成与掌握分别记录。你的说明、修改和验证结果会影响下一次课程。</p></div><div class="record-stats"><div class="record-stat"><strong>${data.courses.filter(c => c.provided).length}</strong><span>课程已提供</span></div><div class="record-stat"><strong>${completed}</strong><span>练习已完成</span></div><div class="record-stat"><strong>${data.courses.filter(c => c.passed_review).length}</strong><span>已通过检查</span></div></div><div class="callout">${connected ? '反馈保存到本机学习记录，后续定时课程可以读取。' : '当前是离线阅读，记录保存在这个浏览器，建议导出备份。'} 自述完成仅代表你已做完练习，导师通过检查的状态另行记录。</div>${saved.length ? `<div class="section-heading"><h2>我的反馈</h2><button class="text-link" id="export-all">${icon('download')}导出全部记录</button></div>${saved.map(r => `<article class="record-card"><div class="record-card-header"><span class="eyebrow">${fullDate(r.date)}</span>${statusBadge(courseByDate(r.date) || {date:r.date,provided:true})}</div><h3>${escape(courseByDate(r.date)?.topic || r.date)}</h3><p>${escape(r.feedback || r.notes || '练习清单已记录，成果说明待补充。')}</p><div class="record-meta"><span>已勾选 ${r.checked?.length || 0} 项练习</span><span>${r.minutes ? '学习 ' + escape(r.minutes) + ' 分钟' : '时长待记录'}</span><a class="text-link" href="#lesson/${r.date}?tab=feedback">继续编辑${icon('arrow')}</a></div></article>`).join('')}` : `<div class="empty-state">${icon('notes')}<h2>从第一份反馈开始</h2><p>完成练习后写下你的判断、代码和检查结果。也可以先记录卡住的位置。</p><a class="button primary" href="#lesson/latest?tab=feedback">写学习反馈${icon('arrow')}</a></div>`}</div>`;
  }
  function parseRoute() {
    const raw = location.hash.slice(1) || 'home';
    const [path, query = ''] = raw.split('?');
    const [page, date] = path.split('/');
    return {page, date, tab:new URLSearchParams(query).get('tab') || 'reading'};
  }
  function render() {
    if (observer) observer.disconnect();
    const route = parseRoute();
    const labels = {home:'今日学习', calendar:'学习日历', roadmap:'成长路线', resources:'参考资料', records:'学习记录', lesson:'课程阅读'};
    let html;
    if (route.page === 'calendar') html = calendarPage();
    else if (route.page === 'roadmap') html = roadmapPage();
    else if (route.page === 'resources') html = resourcesPage();
    else if (route.page === 'records') html = recordsPage();
    else if (route.page === 'lesson') {
      const course = courseByDate(route.date);
      html = course ? lessonPage(course, route.tab) : `<div class="page"><div class="empty-state"><h1>没有找到这一天的课程</h1><a class="button" href="#calendar">返回学习日历</a></div></div>`;
    } else html = homePage();
    $('main').innerHTML = html;
    $('page-label').textContent = labels[route.page] || '今日学习';
    document.title = (route.page === 'lesson' ? courseByDate(route.date)?.topic || '课程' : labels[route.page] || '今日学习') + ' · 学习空间';
    nav();
    bindPage(route);
  }
  function bindPage(route) {
    document.querySelectorAll('[data-filter]').forEach(button => button.onclick = () => {
      if (button.dataset.type === 'calendar') routeFilter = button.dataset.filter;
      else resourceFilter = button.dataset.filter;
      render();
    });
    function shiftMonth(direction) {
      const [y,m] = month.split('-').map(Number);
      month = new Date(Date.UTC(y,m-1+direction,1)).toISOString().slice(0,7);
      render();
    }
    if ($('prev-month')) $('prev-month').onclick = () => shiftMonth(-1);
    if ($('next-month')) $('next-month').onclick = () => shiftMonth(1);
    if ($('current-month')) $('current-month').onclick = () => {month = data.today.slice(0,7); render();};
    document.querySelectorAll('[data-section]').forEach(link => link.onclick = event => {
      event.preventDefault();
      document.getElementById(link.dataset.section)?.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
    });
    if (document.querySelector('.lesson-toc')) {
      observer = new IntersectionObserver(entries => {
        for (const entry of entries) if (entry.isIntersecting) {
          document.querySelectorAll('.toc-link').forEach(link => link.classList.toggle('active', link.dataset.section === entry.target.id));
        }
      }, {rootMargin:'-100px 0px -65% 0px',threshold:0});
      document.querySelectorAll('.lesson-article>section').forEach(section => observer.observe(section));
    }
    document.querySelectorAll('.copy-code').forEach(button => {
      button.innerHTML = `${icon('copy')}复制代码`;
      button.onclick = async () => {
        const code = button.closest('.code-block').querySelector('code').textContent;
        await copy(code);
        button.innerHTML = `${icon('check')}已复制`;
        setTimeout(() => { if (button.isConnected) button.innerHTML = `${icon('copy')}复制代码`; },1800);
      };
    });
    if (route.page === 'lesson') {
      const course = courseByDate(route.date);
      if (!course?.provided) return;
      document.querySelectorAll('[data-task]').forEach(input => input.onchange = () => {
        const record = getRecord(course.date);
        record.checked = [...document.querySelectorAll('[data-task]:checked')].map(el => Number(el.dataset.task));
        if (record.checked.length !== course.exercises.length) record.completed = false;
        record.draft_updated_at = new Date().toISOString();
        records[course.date] = record;
        store();
        $('task-count').textContent = `${record.checked.length} / ${course.exercises.length}`;
        $('task-fill').style.width = `${record.checked.length * 100 / Math.max(course.exercises.length,1)}%`;
        $('task-save-status').textContent = '练习清单已保存到浏览器，点击保存后同步学习记录。';
      });
      if ($('save-tasks')) $('save-tasks').onclick = async () => { await saveRecord(course.date); $('task-save-status').textContent = connected ? '已保存到本机学习记录。' : '已保存到浏览器。'; };
      if ($('feedback-form')) {
        const capture = () => {
          const record = getRecord(course.date);
          record.feedback = $('feedback-text').value;
          record.notes = $('notes-text').value;
          record.minutes = $('study-minutes').value;
          record.draft_updated_at = new Date().toISOString();
          records[course.date] = record;
          store();
          $('mark-complete').disabled = !(record.checked?.length === course.exercises.length && record.feedback.trim());
          return record;
        };
        ['feedback-text','notes-text','study-minutes'].forEach(id => $(id).addEventListener('input', () => {
          capture(); $('feedback-status').textContent = connected ? '草稿已保存在浏览器，点击保存后提交到学习记录。' : '草稿已保存在当前浏览器。';
        }));
        $('feedback-form').onsubmit = async event => {event.preventDefault(); capture(); if (await saveRecord(course.date)) $('feedback-status').textContent = connected ? '已保存到本机学习记录。' : '已保存到这个浏览器。';};
        $('export-feedback').onclick = () => {capture(); exportRecord(course.date);};
        $('mark-complete').onclick = async () => {
          const record = capture();
          if (!record.feedback.trim() || record.checked?.length !== course.exercises.length) return toast('请先完成练习清单并填写成果。');
          record.completed = true;
          if (await saveRecord(course.date)) {render(); toast(pages ? '已在本浏览器标记完成。' : '已报告完成，等待导师检查。');}
        };
      }
    }
    if ($('export-all')) $('export-all').onclick = () => download('学习记录.json', JSON.stringify(records,null,2),'application/json');
  }
  async function copy(text) {
    try {await navigator.clipboard.writeText(text);} catch {
      const area = document.createElement('textarea'); area.value = text; area.style.position = 'fixed'; area.style.opacity = '0'; document.body.append(area); area.select(); document.execCommand('copy'); area.remove();
    }
  }
  async function saveRecord(date) {
    const record = getRecord(date);
    if (record.minutes !== '' && (!/^\d+$/.test(String(record.minutes)) || Number(record.minutes) > 1440)) {toast('学习时长应为 0–1440 分钟。'); return false;}
    record.saved_at = new Date().toISOString();
    records[date] = record; store();
    if (!connected) {toast('已保存到这个浏览器，可导出反馈。'); nav(); return true;}
    try {
      const response = await fetch('/api/feedback', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...record,date})});
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || '保存失败');
      records[date] = result.record; store(); nav();
      toast('已保存到本机学习记录。'); return true;
    } catch(error) {toast(`${error.message}，草稿仍保存在浏览器。`); return false;}
  }
  function download(name, text, type='text/markdown;charset=utf-8') {
    const url = URL.createObjectURL(new Blob([text],{type})); const link = document.createElement('a'); link.href = url; link.download = name; link.click(); setTimeout(() => URL.revokeObjectURL(url),1000);
  }
  function exportRecord(date) {
    const r = getRecord(date); const c = courseByDate(date);
    const text = `# ${date} 学习反馈\n\n主题：${c?.topic || date}\n实际学习时长：${r.minutes || '未填写'} 分钟\n完成自述：${r.completed ? '已完成，待检查' : '仍在学习'}\n\n## 练习清单\n\n${(c?.exercises || []).map((x,i)=>`- [${r.checked?.includes(i) ? 'x' : ' '}] ${x}`).join('\n')}\n\n## 成果与理解\n\n${r.feedback}\n\n## 随手笔记\n\n${r.notes}\n`;
    download(`${date}-学习反馈.md`,text); toast('学习反馈已导出。');
  }
  function search() {
    const q = $('search-input').value.trim().toLowerCase();
    const courses = data.courses.filter(c => !q || `${c.topic} ${c.date} ${c.track} ${c.summary} ${(c.sections||[]).map(s=>s.text).join(' ')}`.toLowerCase().includes(q));
    $('search-results').innerHTML = courses.length ? courses.map(c=>`<a class="search-result" href="#lesson/${c.date}"><strong>${escape(c.topic)}</strong><small>${monthDay(c.date)} · ${escape(c.track)} · ${c.provided ? '完整课程' : '学习计划'}</small></a>`).join('') : '<div class="search-empty">没有找到对应课程。试试“模块”“Python”或日期。</div>';
    document.querySelectorAll('.search-result').forEach(link=>link.onclick=()=>{$('search-dialog').close();});
  }
  function openSearch() {$('search-dialog').showModal(); $('search-input').value=''; search(); $('search-input').focus();}
  function syncSidebarAccessibility() {
    const hidden = window.innerWidth <= 760 ? !document.body.classList.contains('sidebar-open') : document.body.classList.contains('sidebar-collapsed');
    $('sidebar').inert = hidden;
    $('sidebar').setAttribute('aria-hidden',String(hidden));
    $('toggle-sidebar').setAttribute('aria-expanded',String(!hidden));
  }
  function closeSidebar() {document.body.classList.remove('sidebar-open'); syncSidebarAccessibility();}
  $('toggle-sidebar').innerHTML = icon('panel');
  $('close-sidebar').innerHTML = icon('close');
  $('search-button').innerHTML = icon('search');
  $('close-search').innerHTML = icon('close');
  $('theme-button').innerHTML = icon(theme === 'dark' ? 'sun' : 'moon');
  $('toggle-sidebar').onclick = () => {
    if (window.innerWidth <= 760) {document.body.classList.toggle('sidebar-open'); $('toggle-sidebar').setAttribute('aria-expanded',document.body.classList.contains('sidebar-open'));}
    else {document.body.classList.toggle('sidebar-collapsed'); $('toggle-sidebar').setAttribute('aria-expanded',!document.body.classList.contains('sidebar-collapsed'));}
    syncSidebarAccessibility();
  };
  $('close-sidebar').onclick = closeSidebar;
  document.querySelector('.skip-link').onclick = event => {event.preventDefault(); $('main').focus();};
  $('sidebar-backdrop').onclick = closeSidebar;
  $('profile-button').onclick = () => {location.hash = '#records';};
  $('search-button').onclick = openSearch;
  $('close-search').onclick = () => $('search-dialog').close();
  $('search-input').oninput = search;
  $('search-dialog').onclick = event => {if(event.target === $('search-dialog')) $('search-dialog').close();};
  $('theme-button').onclick = () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next; $('theme-button').innerHTML = icon(next === 'dark' ? 'sun' : 'moon'); $('theme-button').setAttribute('aria-label', next === 'dark' ? '切换浅色模式' : '切换深色模式');
    try {localStorage.setItem('learning-theme',next);} catch {}
  };
  document.addEventListener('keydown', event => {if ((event.metaKey || event.ctrlKey) && event.key === 'k') {event.preventDefault(); openSearch();} if(event.key === 'Escape') closeSidebar();});
  window.addEventListener('hashchange', () => {clearTimeout(autoSaveTimer); closeSidebar(); render(); window.scrollTo(0,0); $('main').focus({preventScroll:true});});
  window.addEventListener('resize',syncSidebarAccessibility);
  async function sync() {
    if (pages) {
      $('connection').innerHTML = '<span></span>静态课程站';
      return;
    }
    if (location.protocol === 'file:') return;
    try {
      const [contentResponse, feedbackResponse] = await Promise.all([fetch('/api/content'),fetch('/api/feedback')]);
      if (!contentResponse.ok || !feedbackResponse.ok) throw new Error('offline');
      data = await contentResponse.json(); data.today = today();
      const serverRecords = await feedbackResponse.json();
      for (const [date, value] of Object.entries(serverRecords)) {
        if (!records[date] || (value.saved_at || '') >= (records[date].draft_updated_at || records[date].saved_at || '')) records[date] = value;
      }
      connected = true; store(); $('connection').innerHTML = '<span></span>记录保存在本机'; render();
    } catch {connected = false; $('connection').innerHTML = '<span></span>离线阅读';}
  }
  render(); syncSidebarAccessibility(); sync();
})();
