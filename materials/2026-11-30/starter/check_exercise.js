const { test } = require('node:test');
const assert = require('node:assert/strict');
const { loadReadings } = require('./state.js');

const lastRows = [{ title: '草图', minutes: 4 }];

async function transitions(request, rows = lastRows) {
  const states = [];
  await loadReadings(request, { phase: 'success', rows }, state => states.push(state));
  return states;
}

test('publishes loading before success and replaces rows', async () => {
  const newRows = [{ title: '工具调用', minutes: 12 }];
  const states = await transitions(async () => ({ ok: true, json: async () => ({ rows: newRows }) }));
  assert.deepEqual(states, [{ phase: 'loading', rows: lastRows }, { phase: 'success', rows: newRows }]);
});

test('a successful empty result clears previously displayed rows', async () => {
  const states = await transitions(async () => ({ ok: true, json: async () => ({ rows: [] }) }));
  assert.deepEqual(states[1], { phase: 'empty', rows: [] });
});

test('HTTP 503 preserves the last result and skips JSON parsing', async () => {
  let parsed = false;
  const states = await transitions(async () => ({ ok: false, status: 503, json: async () => { parsed = true; } }));
  assert.equal(parsed, false);
  assert.deepEqual(states[1], { phase: 'failure', rows: lastRows, message: 'HTTP 503' });
});

test('a rejected request also preserves the last result', async () => {
  const states = await transitions(async () => { throw new Error('network unavailable'); });
  assert.deepEqual(states[1], { phase: 'failure', rows: lastRows, message: 'network unavailable' });
});

test('failure before the first success has no rows to restore', async () => {
  const states = await transitions(async () => { throw new Error('network unavailable'); }, []);
  assert.deepEqual(states[1], { phase: 'failure', rows: [], message: 'network unavailable' });
});
