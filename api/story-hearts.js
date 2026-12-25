const { get, put } = require('@vercel/blob');

// One private counter per published story. Preview taps never reach live totals.
const stories = new Set(['united-logo', 'why-united-nights', 'the-blessing-movement']);
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function counter(path, batch) {
  for (let attempt = 0; attempt < 6; attempt++) {
    const file = await get(path, { access: 'private', useCache: false });
    const state = file ? await new Response(file.stream).json() : { total: 0, recent: [] };
    if (!batch || state.recent.includes(batch.id)) return state.total;
    if (file && !file.blob.etag) throw new Error('Missing counter version');
    state.total += batch.taps;
    // Only retain short-lived retry IDs, never reader identities.
    state.recent = [batch.id, ...state.recent.slice(0, 127)];
    try {
      await put(path, JSON.stringify(state), {
        access: 'private', addRandomSuffix: false, contentType: 'application/json',
        allowOverwrite: !!file, ...(file ? { ifMatch: file.blob.etag } : {})
      });
      return state.total;
    } catch (error) {
      // A simultaneous first write can also race when the blob doesn't exist.
      if (attempt === 5 || (file && error.name !== 'BlobPreconditionFailedError'
          && !/precondition|etag/i.test(error.message))) throw error;
      await wait(25 * (attempt + 1) + Math.random() * 75);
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
  const scope = process.env.VERCEL_ENV === 'production' ? 'live' : 'preview';
  try {
    const total = await counter('hearts/' + scope + '/' + story + '.json', batch);
    return res.status(200).json({ hearts: total >= 100 ? total : null });
  } catch (error) {
    console.error('Story hearts', story, error.name);
    return res.status(503).json({ error: 'Counter temporarily unavailable' });
  }
};
