/* Browser and Node share these data functions. No DOM or network here. */
(function (root) {
  'use strict';

  function createReadings() {
    return [
      {id: 1, title: '模块阅读', minutes: 8, isRead: false},
      {id: 2, title: 'SQL入门', minutes: 15, isRead: true},
      {id: 3, title: '工具调用', minutes: 12, isRead: false}
    ];
  }

  function selectReadings(readings, unreadOnly) {
    // Exercise: keep all items when false, only unread items when true.
    // Always preserve order and the input records.
    return readings.slice();
  }

  function summarize(readings) {
    const unread = readings.filter(reading => reading.isRead === false);
    return {
      totalCount: readings.length,
      unreadCount: unread.length,
      unreadMinutes: unread.reduce((sum, reading) => sum + reading.minutes, 0)
    };
  }

  function markRead(readings, id) {
    return readings.map(reading =>
      reading.id === id && reading.isRead === false
        ? {...reading, isRead: true}
        : reading
    );
  }

  const api = {createReadings, selectReadings, summarize, markRead};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.ReadingState = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
