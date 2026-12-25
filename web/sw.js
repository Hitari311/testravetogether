// DriveWatch helper: adds your Google sign-in to Drive video requests
// (the video player can't send it by itself). Only touches requests marked with "dwauth".
let token = null;

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('message', e => {
  if (e.data && e.data.type === 'token') token = e.data.token || null;
});

async function askPageForToken(fresh) {
  const pages = await self.clients.matchAll({ type: 'window' });
  for (const page of pages) {
    const t = await new Promise(res => {
      const ch = new MessageChannel();
      ch.port1.onmessage = ev => res(ev.data || null);
      page.postMessage({ type: 'need-token', fresh: !!fresh }, [ch.port2]);
      setTimeout(() => res(null), fresh ? 14000 : 4000);
    });
    if (t) return t;
  }
  return null;
}

self.addEventListener('fetch', e => {
  let url;
  try { url = new URL(e.request.url); } catch (err) { return; }
  if (url.hostname !== 'www.googleapis.com' || !url.searchParams.has('dwauth')) return;
  e.respondWith((async () => {
    url.searchParams.delete('dwauth');
    if (!token) token = await askPageForToken();
    const range = e.request.headers.get('range');
    const ask = tok => {
      const headers = new Headers();
      if (range) headers.set('Range', range);
      if (tok) headers.set('Authorization', 'Bearer ' + tok);
      return fetch(url.toString(), { headers, mode: 'cors', credentials: 'omit' });
    };
    const used = token;
    let r = await ask(used);
    // the sign-in ran out in the middle of the video: get a new one and carry on, the player never notices
    if (r.status === 401 && used) {
      if (token === used) token = await askPageForToken(true);
      if (token && token !== used) r = await ask(token);
      else { token = null; r = await ask(null); } // no newer one: the shared link still works without it
    }
    return r;
  })());
});
