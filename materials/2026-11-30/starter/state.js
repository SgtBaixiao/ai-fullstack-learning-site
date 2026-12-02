async function loadReadings(request, previous, publish) {
  publish({ phase: 'loading', rows: previous.rows });
  try {
    const response = await request();
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const body = await response.json();
    if (!Array.isArray(body.rows)) {
      throw new Error('目录格式错误');
    }
    publish({ phase: body.rows.length ? 'success' : 'empty', rows: body.rows });
  } catch (error) {
    publish({ phase: 'failure', rows: [], message: error.message });
  }
}

if (typeof module !== 'undefined') module.exports = { loadReadings };
