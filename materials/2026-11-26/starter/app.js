(function () {
  'use strict';
  const {createReadings, markRead, restoreUnread, summarize} = window.ReadingState;
  const state = {current: createReadings(), previous: null, identity: null};
  const notice = document.querySelector('#notice');

  function drawList(element, readings, interactive) {
    element.replaceChildren();
    for (const reading of readings) {
      const row = document.createElement('li');
      const details = document.createElement('div');
      const title = document.createElement('h3');
      title.textContent = reading.title;
      const metadata = document.createElement('p');
      metadata.textContent = `${reading.minutes}分钟 · ${reading.progress.isRead ? '已读' : '未读'}`;
      details.append(title, metadata); row.append(details);
      if (interactive) {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = reading.progress.isRead ? '恢复未读' : '标记已读';
        button.setAttribute('aria-label', `${reading.title}：${button.textContent}`);
        button.addEventListener('click', () => update(reading.id, !reading.progress.isRead));
        row.append(button);
      }
      element.append(row);
    }
  }

  function update(id, isRead) {
    const before = state.current;
    const snapshot = JSON.stringify(before);
    const next = isRead ? markRead(before, id) : restoreUnread(before, id);
    if (next === before) {
      notice.textContent = '没有产生新状态。若点击的是已读文章的恢复按钮，请检查restoreUnread。';
      return;
    }
    const oldArticle = before.find(reading => reading.id === id);
    const newArticle = next.find(reading => reading.id === id);
    state.identity = {sameArray: before === next, sameArticle: oldArticle === newArticle,
                      sameProgress: oldArticle.progress === newArticle.progress};
    state.previous = before;
    state.current = next;
    notice.textContent = JSON.stringify(before) === snapshot
      ? '旧状态数值保持，可以对照或撤销。'
      : '发现问题：更新后，旧状态的数值也变了。';
    console.log('update', {id, before, next, identity: state.identity});
    render();
  }

  function render() {
    const counts = summarize(state.current);
    document.querySelector('#current-summary').textContent = `未读${counts.unreadCount}篇 · ${counts.unreadMinutes}分钟`;
    drawList(document.querySelector('#current-list'), state.current, true);
    const old = state.previous;
    document.querySelector('#before-summary').textContent = old
      ? `未读${summarize(old).unreadCount}篇 · ${summarize(old).unreadMinutes}分钟` : '尚无历史';
    drawList(document.querySelector('#before-list'), old || [], false);
    document.querySelector('#undo').disabled = !old;
    document.querySelector('#identity').textContent = state.identity ? JSON.stringify(state.identity, null, 2) : '尚无更新。';
  }

  document.querySelector('#undo').addEventListener('click', () => {
    if (!state.previous) return;
    state.current = state.previous; state.previous = null; state.identity = null;
    notice.textContent = '已换回保存的数组引用；请核对数值是否真的恢复。'; render();
  });
  document.querySelector('#reset').addEventListener('click', () => {
    state.current = createReadings(); state.previous = null; state.identity = null;
    notice.textContent = '示例已重置。'; render();
  });
  render();
})();
