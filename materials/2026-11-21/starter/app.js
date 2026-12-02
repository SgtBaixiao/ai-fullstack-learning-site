(function () {
  'use strict';
  const {createReadings, selectReadings, summarize, markRead} = window.ReadingState;
  const state = {readings: createReadings(), unreadOnly: false};
  const list = document.querySelector('#reading-list');
  const filter = document.querySelector('#unread-only');
  const summary = document.querySelector('#summary');
  const empty = document.querySelector('#empty');

  function render() {
    const visible = selectReadings(state.readings, state.unreadOnly);
    const counts = summarize(state.readings);
    summary.textContent = `共${counts.totalCount}篇 · 未读${counts.unreadCount}篇 · 未读耗时${counts.unreadMinutes}分钟`;
    list.replaceChildren();
    for (const reading of visible) {
      const row = document.createElement('li');
      const details = document.createElement('div');
      const title = document.createElement('h2');
      title.textContent = reading.title;
      const metadata = document.createElement('p');
      metadata.textContent = `${reading.minutes}分钟 · ${reading.isRead ? '已读' : '未读'}`;
      details.append(title, metadata);
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = reading.isRead ? '已读' : '标记已读';
      button.disabled = reading.isRead;
      button.setAttribute('aria-label', `${reading.title}：${button.textContent}`);
      button.addEventListener('click', () => {
        state.readings = markRead(state.readings, reading.id);
        console.log('markRead', reading.id, state.readings);
        render();
      });
      row.append(details, button);
      list.append(row);
    }
    empty.hidden = visible.length !== 0;
    console.log('render', {unreadOnly: state.unreadOnly, visibleIds: visible.map(r => r.id)});
  }

  filter.addEventListener('change', () => {
    state.unreadOnly = filter.checked;
    console.log('filter', state.unreadOnly);
    render();
  });
  document.querySelector('#reset').addEventListener('click', () => {
    state.readings = createReadings();
    state.unreadOnly = false;
    filter.checked = false;
    render();
  });
  render();
})();
