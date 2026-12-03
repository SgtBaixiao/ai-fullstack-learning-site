export function toViewModel(payload) {
  if (payload === null || typeof payload !== 'object' || !Array.isArray(payload.items)) {
    throw new TypeError('items 必须是数组');
  }
  if (!payload.items.every(row => row && typeof row.title === 'string' &&
      Number.isInteger(row.minutes) && row.minutes > 0)) {
    throw new TypeError('条目需要标题和正整数分钟数');
  }
  // 练习：核对字段契约，再决定何时允许显示 0。
  const total = payload.matchCount ?? 0;
  return {
    total,
    shown: payload.items.length,
    items: payload.items.map(({ title, minutes }) => ({ title, minutes })),
  };
}

export async function readCatalog(url, request = fetch) {
  const response = await request(url);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return toViewModel(await response.json());
}
