// DriveWatch helper: adds your Google sign-in to Drive video requests
// (the video player can't send it by itself). Only touches requests marked with "dwauth".
let token = null;

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('message', e => {
  if (e.data && e.data.type === 'token') token = e.data.token || null;
});

async function askPageForToken() {
  const pages = await self.clients.matchAll({ type: 'window' });
  for (const page of pages) {
    const t = await new Promise(res => {
      const ch = new MessageChannel();
      ch.port1.onmessage = ev => res(ev.data || null);
      page.postMessage({ type: 'need-token' }, [ch.port2]);
      setTimeout(() => res(null), 1500);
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
    const headers = new Headers();
    const range = e.request.headers.get('range');
    if (range) headers.set('Range', range);
    if (token) headers.set('Authorization', 'Bearer ' + token);
    return fetch(url.toString(), { headers, mode: 'cors', credentials: 'omit' });
  })());
});
