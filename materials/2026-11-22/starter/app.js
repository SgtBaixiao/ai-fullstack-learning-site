'use strict';
const form = document.querySelector('#query-form');
const maximum = document.querySelector('#maximum');
const button = form.querySelector('button');
const status = document.querySelector('#status');
const items = document.querySelector('#items');
const empty = document.querySelector('#empty');
const payload = document.querySelector('#payload');

form.addEventListener('submit', async event => {
  event.preventDefault();
  const query = new URLSearchParams({max_minutes: maximum.value});
  const target = `/api/readings?${query.toString()}`;
  document.querySelector('#request').textContent = `GET ${target}`;
  status.textContent = '正在查询…';
  items.replaceChildren();
  empty.hidden = true;
  payload.textContent = '';
  button.disabled = true;
  try {
    const response = await fetch(target);
    const body = await response.json();
    console.log('HTTP response', response.status, body);
    payload.textContent = JSON.stringify(body, null, 2);
    if (!response.ok) {
      status.textContent = `HTTP ${response.status} · ${body.error.message}`;
      return;
    }
    status.textContent = `HTTP ${response.status} · 找到${body.count}篇`;
    for (const reading of body.items) {
      const item = document.createElement('li');
      item.textContent = `${reading.title} · ${reading.minutes}分钟 · ${reading.is_read ? '已读' : '未读'}`;
      items.append(item);
    }
    empty.hidden = body.items.length !== 0;
  } catch (error) {
    status.textContent = `请求或响应读取失败：${error.message}`;
  } finally {
    button.disabled = false;
  }
});
