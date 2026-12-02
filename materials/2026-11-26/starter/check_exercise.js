'use strict';
const assert = require('node:assert/strict');
const {createReadings, setReadStatus, markRead, restoreUnread, summarize} = require('./state.js');
const tests = [
  ['每次目录独立，初始统计正确', () => {
    const a = createReadings(); const b = createReadings();
    a[0].progress.isRead = true;
    assert.equal(b[0].progress.isRead, false);
    assert.deepEqual(summarize(b), {unreadCount: 2, unreadMinutes: 20});
  }],
  ['标记指定文章并保留字段', () => {
    const next = markRead(createReadings(), 11);
    assert.equal(next[0].progress.isRead, true);
    assert.equal(next[0].title, '模块阅读');
    assert.equal(next[0].minutes, 8);
    assert.deepEqual(summarize(next), {unreadCount: 1, unreadMinutes: 12});
  }],
  ['标记后旧目录的数值保持', () => {
    const before = createReadings(); const snapshot = JSON.stringify(before);
    markRead(before, 11); assert.equal(JSON.stringify(before), snapshot);
  }],
  ['修改新进度不能改掉历史', () => {
    const before = createReadings(); const next = markRead(before, 11);
    next[0].progress.isRead = 'changed-in-result';
    assert.equal(before[0].progress.isRead, false);
  }],
  ['无变化与不存在编号保留输入', () => {
    const before = createReadings();
    assert.equal(markRead(before, 21), before);
    assert.equal(markRead(before, 999), before);
    assert.equal(setReadStatus(before, 11, false), before);
  }],
  ['空目录与参数类型', () => {
    const empty = [];
    assert.equal(markRead(empty, 11), empty);
    assert.deepEqual(summarize(empty), {unreadCount: 0, unreadMinutes: 0});
    for (const id of [0, -1, 11.5, '11', true, Number.MAX_SAFE_INTEGER + 1]) {
      assert.throws(() => setReadStatus(createReadings(), id, true), TypeError);
    }
    for (const status of [0, 1, 'false', null]) {
      assert.throws(() => setReadStatus(createReadings(), 11, status), TypeError);
    }
  }],
  ['更新时保留其他文章', () => {
    const before = createReadings(); const other = JSON.stringify(before.slice(1));
    const next = markRead(before, 11);
    assert.equal(JSON.stringify(next.slice(1)), other);
    assert.equal(next[1], before[1]); assert.equal(next[2], before[2]);
  }],
  ['恢复指定文章且原来已读的记录保持', () => {
    const before = createReadings(); const next = restoreUnread(before, 21);
    assert.equal(next[1].progress.isRead, false);
    assert.equal(before[1].progress.isRead, true);
    assert.deepEqual(summarize(next), {unreadCount: 3, unreadMinutes: 35});
  }],
  ['恢复时的新编号与额外进度字段', () => {
    const before = [{id: 70, title: '新文章', minutes: 4,
                     progress: {isRead: true, source: 'manual'}},
                    {id: 80, title: '其他文章', minutes: 6, progress: {isRead: false}}];
    const snapshot = JSON.stringify(before); const next = restoreUnread(before, 70);
    assert.equal(next[0].progress.isRead, false);
    assert.equal(next[0].progress.source, 'manual');
    assert.equal(JSON.stringify(before), snapshot);
    assert.equal(next[1], before[1]);
  }],
  ['连续标记的每一份历史保持', () => {
    const a = createReadings(); const b = markRead(a, 11); const c = markRead(b, 31);
    assert.deepEqual([summarize(a).unreadMinutes, summarize(b).unreadMinutes, summarize(c).unreadMinutes], [20, 12, 0]);
  }],
  ['恢复无变化、缺失编号和非法参数', () => {
    const input = createReadings();
    assert.equal(restoreUnread(input, 11), input);
    assert.equal(restoreUnread(input, 999), input);
    assert.throws(() => restoreUnread(input, '21'), TypeError);
  }],
  ['标记额外字段与非首行编号', () => {
    const before = [{id: 90, title: '已读', minutes: 3, progress: {isRead: true}},
                    {id: 80, title: '未读', minutes: 6, progress: {isRead: false, source: 'manual'}}];
    const next = markRead(before, 80);
    assert.equal(next[1].progress.isRead, true);
    assert.equal(next[1].progress.source, 'manual');
    assert.equal(before[1].progress.isRead, false);
  }]
];
let failed = 0;
for (const [name, run] of tests) {
  try { run(); console.log(`PASS ${name}`); }
  catch (error) { failed++; console.log(`FAIL ${name}\n${error.message}`); }
}
console.log(`${tests.length - failed}通过，${failed}失败，共${tests.length}项。`);
process.exitCode = failed ? 1 : 0;
