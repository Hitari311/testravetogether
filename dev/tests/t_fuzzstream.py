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
          "const app = express(), srv = http.createServer(app); app.use('/', ExpressPeerServer(srv, { path: '/' })); srv.listen(9003, '127.0.0.1');")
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
    pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9003, path: '/', secure: false }); }")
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
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        hc, h = page(b, 'Hosty', {'roomPass': 'pw12345'})
        gc, g = page(b, 'Guesty', {'joinPass': 'pw12345'})
        h.evaluate("() => startHost('NET5')"); h.wait_for_timeout(1500); g.evaluate("() => joinRoom('NET5')")
        for i in range(20):
            h.wait_for_timeout(500)
            if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); break
        check('connected', wait_conn(h, g, 20, 'first') is not None)
        import random; random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
        VID = [('vidMovie00001', 'A Movie (2020).mp4'), ('vidS1E100001', 'Show.S01E01.mp4'), ('vidS1E200001', 'Show.S01E02.mp4')]
        LOAD = "([i, n]) => { S.bypassPick = true; loadFile({kind:'drive', id:i, name:n}, true); S.bypassPick=false; }"
        acts = ['toggle', 'toggle', 'seek', 'seek', 'next', 'hload', 'gload', 'drop', 'stop', 'start', 'gstop', 'close', 'fs']
        if len(sys.argv) > 3: # Drive refuses the partner all the time
            g.route(re.compile(r'https://www\.googleapis\.com/drive/.*alt=media.*'), lambda r: r.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='Sorry'))
            acts = [a for a in acts if a not in ('stop', 'gstop')]
        h.evaluate(LOAD, list(VID[0])); h.wait_for_timeout(2500); h.evaluate("() => P.play()"); h.wait_for_timeout(1000); h.evaluate("() => shareStart('video')"); h.wait_for_timeout(4000)
        bad = 0
        for step in range(int(sys.argv[2]) if len(sys.argv) > 2 else 40):
            who, a = random.choice([h, g]), random.choice(acts)
            try:
                if a == 'toggle': who.evaluate("() => S.current && userPlayPause()")
                elif a == 'seek': who.evaluate("t => S.current && userSeek(t)", random.uniform(5, 130))
                elif a == 'next': who.evaluate("() => S.current && $('#skipBtn').click()")
                elif a == 'hload': h.evaluate(LOAD, list(random.choice(VID)))
                elif a == 'gload': g.evaluate(LOAD, list(random.choice(VID)))
                elif a == 'drop': who.evaluate("() => S.conn && S.conn.close()")
                elif a == 'stop': h.evaluate("() => shareStop()")
                elif a == 'start': h.evaluate("() => { if (!SH.mode && S.current) return shareStart('video'); }")
                elif a == 'gstop': g.evaluate("() => { const b = [...document.querySelectorAll('#shareBar button')].pop(); if (b && S.streamIn) b.click(); }")
                elif a == 'close': who.evaluate("() => stopPlayback(true)")
                elif a == 'fs': g.evaluate("() => $('#fsBtn').click()")
            except Exception as e: print('act err', a, str(e)[:200])
            h.wait_for_timeout(random.choice([150, 700, 1800]))
            print(a, end=' ', flush=True)
            if step % 5 == 4:
                Q = "() => ({ cur: S.current && S.current.id, t: +P.time().toFixed(1), paused: P.paused(), mode: SH.mode, inn: !!S.streamIn, err: $('#errNote').classList.contains('show') && $('#errNote').textContent, open: !!(S.conn && S.conn.open), pick: !!S.pick, up: !!S.upNext })"
                for k in range(40):
                    h.wait_for_timeout(500); x, y = h.evaluate(Q), g.evaluate(Q)
                    ok_ = x['open'] and y['open'] and x['cur'] == y['cur'] and bool(x['mode']) == y['inn'] and not x['err'] and not y['err'] and (not x['cur'] or (x['paused'] == y['paused'] and abs(x['t'] - y['t']) < 1.5))
                    if ok_ and k >= 4: break
                print('\n', step, 'OK' if ok_ else f'MISMATCH H {x} G {y}', flush=True); bad += not ok_
        check('no mismatches', bad == 0, bad)
        check('no page errors', not h.errors and not g.errors, (h.errors[:3], g.errors[:3]))
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
