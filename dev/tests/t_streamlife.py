import sys, os, json, subprocess, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
# Drive refuses the partner → the host's computer streams by itself, over a real WebRTC call, with the subtitles.
# Needs `npm install peer@1 peerjs@1.5.4` in /tmp/ps (skipped otherwise).
PS = '/tmp/ps/node_modules'
if not os.path.exists(PS + '/peer') or not os.path.exists(PS + '/peerjs/dist/peerjs.min.js'):
    print('SKIP: npm install peer@1 peerjs@1.5.4 in /tmp/ps first'); sys.exit(0)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info, flush=True)
    ok = ok and cond
def server():
    js = (f"const express = require('{PS}/express'), http = require('http'), {{ ExpressPeerServer }} = require('{PS}/peer');"
          "const app = express(), srv = http.createServer(app); app.use('/', ExpressPeerServer(srv, { path: '/' })); srv.listen(9006, '127.0.0.1');")
    return subprocess.Popen(['node', '-e', js], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
PJS = open(PS + '/peerjs/dist/peerjs.min.js').read()
def page(b, name, extra):
    ctx = b.new_context(bypass_csp=True)
    pg = ctx.new_page(); pg.set_viewport_size({'width': 1100, 'height': 700})
    c = {'name': name, 'apiKey': 'TESTKEY', 'folder': 'ROOTFOLDER01'}; c.update(extra)
    pg.add_init_script(H.INIT % json.dumps(c))
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.route(re.compile(r'https://unpkg\.com/peerjs.*'), lambda r: r.fulfill(status=200, headers={'Content-Type': 'application/javascript', 'Access-Control-Allow-Origin': '*'}, body=PJS))
    pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), H.drive_route([]))
    pg.route(re.compile(r'https://(?!www\.googleapis\.com/drive|unpkg\.com/peerjs).*'), H.block)
    pg.goto(H.BASE + 'index.html'); pg.wait_for_timeout(1200)
    pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9006, path: '/', secure: false }); }")
    pg.errors = errors
    return ctx, pg
ST = "() => ({ open: !!(S.conn && S.conn.open), welcomed: !!S.welcomed, room: $('#room').classList.contains('active'), status: ($('#statusTxt') || {}).textContent || '', cur: S.current && S.current.id, t: +P.time().toFixed(1), paused: P.paused() })"
def connected(h, g):
    a, b_ = h.evaluate(ST), g.evaluate(ST)
    return a['open'] and b_['open'] and b_['welcomed'] and a['room'] and b_['room']
def wait_conn(h, g, secs, label):
    t0 = time.time()
    while time.time() - t0 < secs:
        if connected(h, g): return time.time() - t0
        h.wait_for_timeout(500)
    return None
srv = server(); time.sleep(1.5)
VTT = "WEBVTT\n\n" + "\n\n".join(f"00:{i//60:02d}:{i%60:02d}.000 --> 00:{(i+2)//60:02d}:{(i+2)%60:02d}.000\nLine {i}" for i in range(0, 148, 2))
SUB = "() => [...document.querySelectorAll('#subBox .cue')].map(c => c.textContent).join('|')"
VIS = "() => { const c = document.querySelector('#subBox .cue'); if (!c) return false; const r = c.getBoundingClientRect(), o = document.querySelector('#stage').getBoundingClientRect(); const pe = $('#subBox').style.pointerEvents; const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return r.width > 0 && r.top >= o.top && r.bottom <= o.bottom && !!e && !!e.closest('#subBox'); }"
MSGS = "() => [...document.querySelectorAll('#msgs .sys, #msgs .sysmsg')].map(e => e.textContent)"
def both(h, g):
    for i in range(6):
        a, c = h.evaluate(SUB), g.evaluate(SUB)
        if a == c and c: break
        h.wait_for_timeout(300)
    return a, c
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        hc, h = page(b, 'Hosty', {'roomPass': 'pw12345'})
        gc, g = page(b, 'Guesty', {'joinPass': 'pw12345'})
        def setup(pg): pg.wait_for_timeout(1200); pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9006, path: '/', secure: false }); }")
        def allow():
            for i in range(24):
                h.wait_for_timeout(500)
                if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); return
                if connected(h, g): return
        g.route(re.compile(r'https://www\.googleapis\.com/drive/.*alt=media.*'), lambda r: r.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='Sorry'))
        LIVE = "async () => { const v = $('#shareVid'); if (!S.streamIn || !v || !v.srcObject) return false; const a = v.currentTime; await new Promise(r => setTimeout(r, 1000)); return v.currentTime - a > 0.5; }"
        def live(secs):
            t0 = time.time()
            while time.time() - t0 < secs:
                if g.evaluate(LIVE): return round(time.time() - t0, 1)
                h.wait_for_timeout(500)
            return None
        LOAD = "() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }"
        h.evaluate("() => startHost('NET8')"); h.wait_for_timeout(1500); g.evaluate("() => joinRoom('NET8')"); allow()
        check('connected', wait_conn(h, g, 20, 'first') is not None)
        h.evaluate(LOAD); h.wait_for_timeout(2500); h.evaluate("() => { if (P.paused()) userPlayPause(); }")
        check('streaming', live(30))
        g.reload(); setup(g); g.evaluate("() => joinRoom('NET8')"); allow()
        t = live(40); check(f'partner closes and reopens the app: stream back after {t} s', t); h.wait_for_timeout(3000)
        x, y = h.evaluate(ST), g.evaluate(ST); check('same spot, playing', abs(x['t'] - y['t']) < 1.5 and not x['paused'], (x['t'], y['t'], x['paused']))
        g.click('#leaveBtn'); g.wait_for_timeout(700); g.evaluate("() => joinRoom('NET8')"); allow()
        t = live(40); check(f'leaves and joins again quickly: stream back after {t} s', t)
        h.reload(); setup(h); h.wait_for_timeout(500); h.evaluate("() => startHost('NET8')")
        ok2 = False; t0 = time.time()
        while time.time() - t0 < 60 and not ok2:
            h.wait_for_timeout(1000)
            if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow')
            if not h.evaluate("() => $('#room').classList.contains('active')"): h.evaluate("() => { if (!S.peer) startHost('NET8'); }")
            ok2 = connected(h, g)
        check(f'your app restarts: together again after {time.time() - t0:.0f} s', ok2, (h.evaluate(ST), g.evaluate(ST)))
        h.evaluate(LOAD); h.wait_for_timeout(2500); h.evaluate("() => { if (P.paused()) userPlayPause(); }")
        t = live(40); check(f'and streams again after {t} s', t)
        h.wait_for_timeout(2500); x, y = h.evaluate(ST), g.evaluate(ST); check('same spot, playing', abs(x['t'] - y['t']) < 1.5 and not x['paused'], (x['t'], y['t'], x['paused']))
        check('no page errors', not h.errors and not g.errors, (h.errors[:3], g.errors[:3]))
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
