const { get, put } = require('@vercel/blob');

// One private counter per published story. Preview taps never reach live totals.
const stories = new Set(['able', 'united-logo', 'why-united-nights', 'the-blessing-movement', 'white-falcon', 'pearl-masters', 'jubileecast', 'united-soundcheck-game']);
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function counter(path, batch) {
  for (let attempt = 0; attempt < 6; attempt++) {
    const file = await get(path, { access: 'private', useCache: false });
    const state = file ? await new Response(file.stream).json() : { total: 0, recent: [] };
    if (!batch || state.recent.includes(batch.id)) return state.total;
    const version = file?.blob?.etag || file?.headers?.get('etag');
    if (file && !version) throw new Error('Missing counter version');
    state.total += batch.taps;
    // Only retain short-lived retry IDs, never reader identities.
    state.recent = [batch.id, ...state.recent.slice(0, 127)];
    try {
      await put(path, JSON.stringify(state), {
        access: 'private', addRandomSuffix: false, contentType: 'application/json',
        ...(file ? { ifMatch: version } : { allowOverwrite: false })
      });
      return state.total;
    } catch (error) {
      // A simultaneous first write can also race when the blob doesn't exist.
      if (attempt === 5) throw error;
      await wait(60 * 2 ** attempt + Math.random() * 100);
    }
  }
}

module.exports = async function handler(req, res) {
  res.setHeader('Cache-Control', 'private, no-store');
  const story = req.query.story;
  if (!stories.has(story)) return res.status(404).end();
  if (!['GET', 'POST'].includes(req.method)) {
    res.setHeader('Allow', 'GET, POST');
    return res.status(405).end();
  }
  let batch;
  if (req.method === 'POST') {
    if (req.headers['sec-fetch-site'] === 'cross-site' ||
        (req.headers.origin && req.headers.origin !== 'https://' + req.headers.host)) {
      return res.status(403).end();
    }
    if (!/^application\/json(?:;|$)/i.test(req.headers['content-type'] || '')) return res.status(415).end();
    if (Number(req.headers['content-length']) > 512) return res.status(413).end();
    batch = req.body;
    if (typeof batch?.id !== 'string' || !/^[a-f0-9-]{36}$/.test(batch.id) ||
        !Number.isInteger(batch.taps) || batch.taps < 1 || batch.taps > 30) return res.status(400).end();
  }
  const scope = process.env.VERCEL_ENV === 'production' ? 'live' : 'preview/' + (process.env.VERCEL_GIT_COMMIT_SHA || 'local');
  try {
    const total = await counter('hearts/' + scope + '/' + story + '.json', batch);
    return res.status(200).json({ hearts: total >= 100 ? total : null });
  } catch (error) {
    console.error('Story hearts', story, error.name, String(error.message).split('vercel_blob_')[0].slice(0, 120));
    return res.status(503).json({ error: 'Counter temporarily unavailable' });
  }
};
