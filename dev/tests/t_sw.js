// sw.js: the sign-in runs out mid-film on PC / the website → a new one is fetched and the same request repeated
const fs = require('fs'), vm = require('vm'), path = require('path');
let ok = true; const check = (n, c, i) => { console.log((c ? 'PASS ' : 'FAIL ') + n, i || ''); ok = ok && c; };
async function run(start, pageGives, valid) {
  const on = {}, log = [], asks = [];
  const page = { postMessage: (m, [port]) => { asks.push(m.fresh); port.postMessage(pageGives(m.fresh)); } };
  const ctx = { URL, Headers, MessageChannel, setTimeout: (f, ms) => { const t = setTimeout(f, ms); t.unref(); return t; }, Promise,
    fetch: async (u, o) => { const a = o.headers.get('Authorization'); log.push([a, o.headers.get('Range'), /dwauth/.test(u)]); return { status: a && !valid.includes(a.slice(7)) ? 401 : 206 }; } };
  ctx.self = { addEventListener: (e, f) => { on[e] = f; }, skipWaiting() {}, clients: { matchAll: async () => [page], claim() {} } };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../../web/sw.js'), 'utf8'), ctx);
  if (start) on.message({ data: { type: 'token', token: start } });
  let p; on.fetch({ request: { url: 'https://www.googleapis.com/drive/v3/files/x?alt=media&key=k&dwauth=1', headers: new Headers({ range: 'bytes=5-' }) }, respondWith: x => { p = x; } });
  return { r: await p, log, asks };
}
(async () => {
  let x = await run('new', () => 'new', ['new']);
  check('working sign-in: one request', x.r.status === 206 && x.log.length === 1 && x.log[0][0] === 'Bearer new');
  x = await run('old', f => f ? 'new' : 'old', ['new']);
  check('run out: renewed, same piece asked again', x.r.status === 206 && x.log.length === 2 && x.log[1][0] === 'Bearer new' && x.log[1][1] === 'bytes=5-' && x.asks[0] === true, JSON.stringify(x.log));
  x = await run(null, () => 'new', ['new']);
  check('helper restarted: asks the page', x.log[0][0] === 'Bearer new');
  x = await run('old', () => null, ['new']);
  check('no sign-in left: shared link', x.r.status === 206 && x.log[1][0] === null);
  console.log(ok ? 'ALL PASS' : 'SOME FAILED'); process.exit(0);
})();
