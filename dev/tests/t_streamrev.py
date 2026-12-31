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
          "const app = express(), srv = http.createServer(app); app.use('/', ExpressPeerServer(srv, { path: '/' })); srv.listen(9004, '127.0.0.1');")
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
    pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9004, path: '/', secure: false }); }")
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
        # the partner on the phone makes the room; the computer joins it and streams (Drive refuses the phone)
        h.route(re.compile(r'https://www\.googleapis\.com/drive/.*alt=media.*'), lambda r: r.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='Sorry'))
        h.evaluate("() => startHost('NET6')"); h.wait_for_timeout(1500); g.evaluate("() => joinRoom('NET6')")
        for i in range(20):
            h.wait_for_timeout(500)
            if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); break
        check('connected', wait_conn(h, g, 20, 'first') is not None)
        for q in (h, g): q.evaluate("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; return renderLib(); }")
        h.evaluate("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }")
        on = False; t0 = time.time()
        while time.time() - t0 < 40 and not on: h.wait_for_timeout(500); on = h.evaluate("() => !!S.streamIn && $('#shareVid').videoWidth > 0")
        check('the computer streams by itself', on)
        h.evaluate("() => { if (P.paused()) userPlayPause(); }"); h.wait_for_timeout(2500)
        x, y = h.evaluate(ST), g.evaluate(ST); check('playing, same spot', not x['paused'] and not y['paused'] and abs(x['t'] - y['t']) < 1.5, (x['t'], y['t']))
        h.evaluate("() => userSeek(143)"); up = None; t0 = time.time()
        while time.time() - t0 < 14 and not up: h.wait_for_timeout(300); up = h.evaluate("() => S.upNext && S.upNext.f.id")
        check('Up next is offered at the end', up == 'vidS1E200001' and g.evaluate("() => !!S.upNext"), (up, h.evaluate(ST), g.evaluate(ST)))
        h.wait_for_timeout(18000); x, y = h.evaluate(ST), g.evaluate(ST)
        check('the next episode plays for both, streamed', x['cur'] == 'vidS1E200001' == y['cur'] and h.evaluate("() => !!S.streamIn") and not y['paused'] and abs(x['t'] - y['t']) < 1.5, (x, y))
        check('no page errors', not h.errors and not g.errors, (h.errors[:3], g.errors[:3]))
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
