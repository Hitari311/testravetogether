"""Test harness for DriveWatch: fake Drive API, fake partner connection, local video."""
import json, re, shutil, sys, time
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright

VID = 'v.mp4'
BLOCKED = set()  # file ids Drive refuses (403 download quota)
import os
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'index.html')
BASE = 'http://localhost:8765/'

FOLDER = 'application/vnd.google-apps.folder'
TREE = {
    'ROOTFOLDER01': [('SHOWFOLDER01', 'My Show', FOLDER), ('vidMovie00001', 'A Movie (2020).mp4', 'video/mp4')],
    'SHOWFOLDER01': [('S1FOLDER0001', 'Season 1', FOLDER), ('S2FOLDER0001', 'Season 2', FOLDER), ('SPFOLDER0001', 'Specials', FOLDER)],
    'S1FOLDER0001': [('vidS1E100001', 'Show.S01E01.mp4', 'video/mp4'), ('vidS1E200001', 'Show.S01E02.mp4', 'video/mp4'),
                     ('vidS1E300001', 'Show.S01E03.mp4', 'video/mp4'), ('subS1E100001', 'Show.S01E01.srt', 'application/x-subrip'),
                     ('subS1E200001', 'Show.S01E02.srt', 'application/x-subrip'), ('SUBSDIR00001', 'Subs', FOLDER)],
    'SUBSDIR00001': [('subS1E300001', 'Show.S01E03.en.srt', 'application/x-subrip')],
    'SUBSDIR00002': [('EPSUBDIR0001', 'Show.S02E01.WEB-GRP', FOLDER)],
    'EPSUBDIR0001': [('subS2E1forced', '1_English.forced.srt', 'x'), ('subS2E1en000', '2_English.srt', 'x'), ('subS2E1ar000', '3_Arabic.srt', 'x')],
    'SPFOLDER0001': [('vidSP0100001', 'Show.S00E01.mp4', 'video/mp4')],
    'S2FOLDER0001': [('SUBSDIR00002', 'Subtitles', FOLDER), ('vidS2E100001', 'Show.S02E01.mp4', 'video/mp4'), ('vidS2E200001', 'Show.S02E02.mp4', 'video/mp4')],
}
PARENT = {c[0]: p for p, kids in TREE.items() for c in kids}
SRT = "1\n00:00:01,000 --> 00:00:05,000\nHello there\n\n2\n00:00:06,000 --> 00:00:09,000\nSecond line\n"

INIT = r"""
window.Peer = function(){ this.on=()=>{}; this.destroy=()=>{}; this.connect=()=>({on(){},send(){},close(){}}); this.call=()=>null; };
try { if (!localStorage.getItem('dw_cfg')) localStorage.setItem('dw_cfg', JSON.stringify(%s)); } catch(e) {}
"""


def drive_route(log):
    def handler(route):
        u = urlparse(route.request.url)
        qs = parse_qs(u.query)
        log.append(route.request.url)
        path = u.path.rstrip('/')
        if path.endswith('/files'):
            m = re.search(r"'([^']+)' in parents", qs.get('q', [''])[0])
            fid = m.group(1) if m else ''
            files = [{'id': i, 'name': n, 'mimeType': t, 'size': '577745', 'createdTime': '2026-0%d-01T00:00:00Z' % (1 + (k * 5) % 9), 'videoMediaMetadata': {'durationMillis': str(1320000 + k * 61000)}} for k, (i, n, t) in enumerate(TREE.get(fid, []))]
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'files': files}),
                                 headers={'Access-Control-Allow-Origin': '*'})
        fid = path.split('/')[-1]
        if qs.get('alt') == ['media']:
            if fid in BLOCKED:
                return route.fulfill(status=403, content_type='application/json', body=json.dumps({'error': {'code': 403, 'message': 'The download quota for this file has been exceeded.', 'errors': [{'reason': 'downloadQuotaExceeded'}]}}), headers={'Access-Control-Allow-Origin': '*'})
            if fid.startswith('sub'):
                return route.fulfill(status=200, body=SRT, headers={'Access-Control-Allow-Origin': '*'})
            return route.fulfill(status=302, headers={'Location': BASE + VID + '?i=' + fid, 'Access-Control-Allow-Origin': '*'})
        if qs.get('fields', [''])[0] == 'name' and fid in TREE:
            nm = 'Season 2' if fid == 'S2FOLDER0001' else fid
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'name': nm}), headers={'Access-Control-Allow-Origin': '*'})
        if 'name' in qs.get('fields', [''])[0] and fid in PARENT:
            nm = [c for c in TREE[PARENT[fid]] if c[0] == fid][0][1]
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({'name': nm, 'mimeType': 'video/mp4'}), headers={'Access-Control-Allow-Origin': '*'})
        if 'parents' in qs.get('fields', [''])[0]:
            return route.fulfill(status=200, content_type='application/json',
                                 body=json.dumps({'parents': [PARENT[fid]]} if fid in PARENT else {}),
                                 headers={'Access-Control-Allow-Origin': '*'})
        return route.fulfill(status=404, body='{}')
    return handler


def block(route):
    return route.abort()


class Page:
    def __init__(self, ctx, name, width=1300, height=800, cfg=None):
        self.name = name
        self.errors = []
        self.drive = []
        self.pg = ctx.new_page()
        self.pg.set_viewport_size({'width': width, 'height': height})
        c = {'name': name, 'apiKey': 'TESTKEY', 'folder': 'ROOTFOLDER01'}
        c.update(cfg or {})
        self.pg.add_init_script(INIT % json.dumps(c))
        self.pg.on('pageerror', lambda e: self.errors.append('PAGEERR ' + str(e)))
        self.pg.on('console', lambda m: self.errors.append('CONSOLE ' + m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        self.pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), drive_route(self.drive))
        self.pg.route(re.compile(r'https://(?!www\.googleapis\.com/drive).*'), block)
        self.pg.goto(BASE + 'index.html')
        self.pg.wait_for_timeout(600)

    def ev(self, js, arg=None):
        return self.pg.evaluate(js, arg)

    def st(self):
        return self.ev("""() => ({cur: S.current && S.current.id, t: +P.time().toFixed(2), paused: P.paused(),
          upNext: S.upNext && S.upNext.f.id, buf: S.remoteBuffering, msgs: [...document.querySelectorAll('#msgs .sys, #msgs .sysmsg')].slice(-4).map(e=>e.textContent)})""")


WIRE = r"""([role, code]) => {
  const me = role, other = role === 'host' ? 'guest' : 'host';
  const handlers = {data: [], close: [], open: []};
  window.__out = [];
  const conn = { open: true, peer: other, send(d) { if (this.open) window.__out.push(JSON.parse(JSON.stringify(d))); },
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); }, close() { if (!this.open) return; this.open = false; window.__out.push({__close: 1}); handlers.close.forEach(f => f()); } };
  window.__in = list => list.forEach(d => { if (d.__close) { if (conn.open) { conn.open = false; handlers.close.forEach(f => f()); } return; } if (conn.open) handlers.data.forEach(f => f(d)); });
  window.__conn = conn;
  S.code = code; S.isHost = role === 'host'; S.peerName = other === 'host' ? 'Hosty' : 'Guesty';
  S.hostWelcomed = true; S.welcomed = true;
  enterRoom();
  attachConn(conn);
  S.welcomed = true; S.hostWelcomed = true;
}"""


class Duo:
    def __init__(self, h, g, latency=0):
        self.h, self.g = h, g
        self.sent = []
        self.latency = latency
        self.q = []  # (deliver_at, target, msgs)

    def pump(self):
        now = time.time()
        for a, z in ((self.h, self.g), (self.g, self.h)):
            out = a.ev("() => { const o = window.__out || []; window.__out = []; return o; }")
            if out:
                self.sent += [(a.name, d.get('type')) for d in out]
                self.q.append((now + self.latency / 1000, z, out))
        due = [x for x in self.q if x[0] <= now]
        self.q = [x for x in self.q if x[0] > now]
        for _, z, out in due:
            z.ev("l => window.__in && window.__in(l)", out)

    def wait(self, ms):
        end = time.time() + ms / 1000
        while time.time() < end:
            self.pump()
            time.sleep(0.03)
        self.pump()


def duo(p, w=(1300, 1300), code='T1', latency=0):
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    h = Page(b.new_context(), 'Hosty', w[0])
    g = Page(b.new_context(), 'Guesty', w[1])
    h.ev(WIRE, ['host', code])
    g.ev(WIRE, ['guest', code])
    d = Duo(h, g, latency)
    if latency:  # what WebRTC stats would report as the round trip (the harness has no real connection)
        for x in (h, g): x.ev("ms => { S.rtt = ms; }", 2 * latency)
    d.wait(800)
    return b, h, g, d


def solo(p, width=1300, height=800, cfg=None):
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    return b, Page(b.new_context(), 'Solo', width, height, cfg)


def fresh():
    shutil.copy(SRC, '/tmp/pt/index.html')


def errs(*pages):
    bad = False
    for x in pages:
        e = [m for m in x.errors if 'net::ERR' not in m and 'peerjs' not in m.lower()]
        if e:
            bad = True
            print(x.name, 'ERRORS:')
            for m in e[:15]:
                print('  ', m[:300])
    if not bad:
        print('no page errors')
