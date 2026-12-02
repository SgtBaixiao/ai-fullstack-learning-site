/* Controlled lesson data. Shared by browser and Node; no DOM or network. */
(function (root) {
  'use strict';
  function createReadings() {
    return [
      {id: 11, title: '模块阅读', minutes: 8, progress: {isRead: false}},
      {id: 21, title: 'SQL入门', minutes: 15, progress: {isRead: true}},
      {id: 31, title: '工具调用', minutes: 12, progress: {isRead: false}}
    ];
  }

  function setReadStatus(readings, id, isRead) {
    if (!Number.isSafeInteger(id) || id <= 0 || typeof isRead !== 'boolean') {
      throw new TypeError('编号必须是正安全整数，状态必须是布尔值');
    }
    const index = readings.findIndex(reading => reading.id === id);
    if (index < 0 || readings[index].progress.isRead === isRead) return readings;
    const next = readings.slice();
    // Exercise: the article is copied, but its nested progress is still shared.
    next[index] = {...readings[index]};
    next[index].progress.isRead = isRead;
    return next;
  }

  function markRead(readings, id) { return setReadStatus(readings, id, true); }
  function restoreUnread(readings, id) {
    // Independent exercise: restore only the specified article; preserve history.
    return readings;
  }

  function summarize(readings) {
    const unread = readings.filter(reading => reading.progress.isRead === false);
    return {unreadCount: unread.length,
            unreadMinutes: unread.reduce((sum, reading) => sum + reading.minutes, 0)};
  }

  const api = {createReadings, setReadStatus, markRead, restoreUnread, summarize};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.ReadingState = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
