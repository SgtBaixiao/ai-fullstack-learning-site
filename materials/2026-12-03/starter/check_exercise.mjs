import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readCatalog, toViewModel } from './view-model.mjs';

const fixture = async name => JSON.parse(await readFile(new URL(name, import.meta.url), 'utf8'));

test('三个匹配与两条展示各有自己的来源', async () => {
  const result = toViewModel(await fixture('catalog.json'));
  assert.equal(result.total, 3);
  assert.equal(result.shown, 2);
  assert.deepEqual(result.items.map(row => row.title), ['模块阅读', '工具调用']);
});
test('显式的数字 0 和空数组是有效结果', async () => {
  assert.deepEqual(toViewModel(await fixture('empty.json')), { total: 0, shown: 0, items: [] });
});
test('缺少 matchCount 不能变成 0', async () => {
  const input = await fixture('missing.json');
  assert.throws(() => toViewModel(input), /matchCount/);
});
test('拒绝 null、字符串、负数和小数', () => {
  for (const value of [null, '0', -1, 1.5]) {
    assert.throws(() => toViewModel({ matchCount: value, items: [] }), /matchCount/);
  }
});
test('匹配总数不能小于已返回条目数', () => {
  assert.throws(() => toViewModel({ matchCount: 0, items: [{ title: '复查', minutes: 2 }] }), /matchCount/);
});
test('items 不是数组时指出字段名', () => {
  assert.throws(() => toViewModel({ matchCount: 0, items: null }), /items/);
});
test('404 在读正文前被拒绝', async () => {
  let decoded = false;
  const request = async () => ({ ok: false, status: 404, json() { decoded = true; } });
  await assert.rejects(readCatalog('unused', request), /HTTP 404/);
  assert.equal(decoded, false);
});
test('200 的无效 JSON 是解析失败', async () => {
  await assert.rejects(readCatalog('unused', async () => new Response('<html>')), SyntaxError);
});
