const buttons = [...document.querySelectorAll('button[data-case]')];
const statusText = document.querySelector('#status');
const results = document.querySelector('#results');
let state = { phase: 'idle', rows: [] };

function render(next) {
  state = next;
  const messages = {
    loading: '正在刷新…', success: `找到 ${next.rows.length} 篇。`, empty: '没有符合条件的文章。',
    failure: `刷新失败：${next.message}。可再次尝试。${next.rows.length ? ' 下方显示上次的结果。' : ''}`,
  };
  statusText.textContent = messages[next.phase];
  results.replaceChildren(...next.rows.map(row => {
    const item = document.createElement('li');
    item.textContent = `${row.title} · ${row.minutes} 分钟`;
    return item;
  }));
}

for (const button of buttons) {
  button.addEventListener('click', async () => {
    buttons.forEach(control => { control.disabled = true; });
    try {
      await loadReadings(() => fetch(`/api/readings?case=${button.dataset.case}`), state, render);
    } finally {
      buttons.forEach(control => { control.disabled = false; });
    }
  });
}
