import { readCatalog } from './view-model.mjs';

const summary = document.querySelector('#summary');
const rows = document.querySelector('#rows');
const buttons = [...document.querySelectorAll('[data-fixture]')];

async function show(url) {
  buttons.forEach(button => { button.disabled = true; });
  rows.replaceChildren();
  summary.textContent = '读取中…';
  try {
    const result = await readCatalog(url);
    summary.textContent = result.total === 0
      ? '没有符合条件的条目（0 条）'
      : `共 ${result.total} 条匹配，此处显示 ${result.shown} 条`;
    for (const row of result.items) {
      const item = document.createElement('li');
      item.textContent = `${row.title} · ${row.minutes} 分钟`;
      rows.append(item);
    }
  } catch (error) {
    summary.textContent = `无法显示目录：${error.message}`;
  } finally {
    buttons.forEach(button => { button.disabled = false; });
  }
}

for (const button of buttons) {
  button.addEventListener('click', () => show(button.dataset.fixture));
}
show('catalog.json');
