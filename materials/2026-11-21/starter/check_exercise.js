'use strict';
const assert = require('node:assert/strict');
const {createReadings, selectReadings, summarize, markRead} = require('./state.js');
const tests = [
  ['初始目录及数据独立', () => {
    const a = createReadings(); const b = createReadings();
    assert.equal(a.length, 3); a[0].title = '改动';
    assert.equal(b[0].title, '模块阅读');
  }],
  ['全部筛选保留顺序并返回新数组', () => {
    const input = createReadings(); const output = selectReadings(input, false);
    assert.deepEqual(output.map(r => r.id), [1, 2, 3]); assert.notEqual(output, input);
  }],
  ['空目录', () => { assert.deepEqual(selectReadings([], false), []); }],
  ['未读统计来自完整目录', () => {
    assert.deepEqual(summarize(createReadings()), {totalCount: 3, unreadCount: 2, unreadMinutes: 20});
  }],
  ['标记按编号修改且不改输入', () => {
    const input = createReadings(); const output = markRead(input, 1);
    assert.equal(input[0].isRead, false); assert.equal(output[0].isRead, true);
    assert.deepEqual(output[1], input[1]); assert.equal(summarize(output).unreadMinutes, 12);
  }],
  ['重复标记与不存在编号', () => {
    const input = markRead(createReadings(), 1);
    assert.deepEqual(markRead(input, 1), input); assert.deepEqual(markRead(input, 999), input);
  }],
  ['空目录统计', () => {
    assert.deepEqual(summarize([]), {totalCount: 0, unreadCount: 0, unreadMinutes: 0});
  }],
  ['只看未读并保留输入', () => {
    const input = createReadings(); const snapshot = JSON.stringify(input);
    assert.deepEqual(selectReadings(input, true).map(r => r.id), [1, 3]);
    assert.equal(JSON.stringify(input), snapshot);
  }],
  ['全部已读时筛选为空', () => {
    const input = createReadings().map(r => ({...r, isRead: true}));
    assert.deepEqual(selectReadings(input, true), []);
  }]
];
let failed = 0;
for (const [name, run] of tests) {
  try { run(); console.log(`PASS ${name}`); }
  catch (error) { failed++; console.log(`FAIL ${name}\n${error.message}`); }
}
console.log(`${tests.length - failed}通过，${failed}失败，共${tests.length}项。`);
process.exitCode = failed ? 1 : 0;
