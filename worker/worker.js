// DriveWatch stream helper.
// YouTube refuses cross-origin calls from ordinary web pages, so the browser
// build sends its player-API requests here and this Worker forwards them.
// Free to deploy on Cloudflare Workers (see README, section 4).
//
// After deploying, put this address in DriveWatch → Settings → "YouTube stream
// helper", in the form  https://your-worker.workers.dev/?url=

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Max-Age': '86400'
};

const forward = k => /^(x-youtube-client-name|x-youtube-client-version|x-goog-visitor-id|user-agent|accept|accept-language|content-type)$/i.test(k);

export default {
  async fetch(req) {
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });

    const target = new URL(req.url).searchParams.get('url');
    if (!target) return new Response('missing ?url=', { status: 400, headers: CORS });

    let u;
    try { u = new URL(target); } catch { return new Response('bad url', { status: 400, headers: CORS }); }
    if (u.protocol !== 'https:' || !/(^|\.)youtube\.com$/.test(u.hostname) || !u.pathname.startsWith('/youtubei/')) {
      return new Response('only https://*.youtube.com/youtubei/* is allowed', { status: 400, headers: CORS });
    }

    const headers = new Headers();
    for (const [k, v] of req.headers) if (forward(k)) headers.set(k, v);

    const body = req.method === 'POST' ? await req.text() : undefined;
    const upstream = await fetch(u.toString(), { method: req.method, headers, body });
    const out = new Headers(CORS);
    out.set('content-type', upstream.headers.get('content-type') || 'application/json');
    return new Response(upstream.body, { status: upstream.status, headers: out });
  }
};
