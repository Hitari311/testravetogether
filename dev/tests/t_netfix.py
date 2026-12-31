import sys, os, json, subprocess, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
# Real PeerJS between two browsers through a local PeerServer: drops, frozen links and server outages must heal.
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
          "const app = express(), srv = http.createServer(app); app.use('/', ExpressPeerServer(srv, { path: '/' })); srv.listen(9002, '127.0.0.1');")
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
    pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9002, path: '/', secure: false }); }")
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
MSGS = "() => [...document.querySelectorAll('#msgs .sys, #msgs .sysmsg')].map(e => e.textContent)"
def let_in(h):
    for i in range(20):
        h.wait_for_timeout(500)
        if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); return
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        hc, h = page(b, 'Hosty', {'roomPass': 'pw12345'})
        gc, g = page(b, 'Guesty', {'joinPass': 'pw12345'})
        sc, s = page(b, 'Sister', {'joinPass': 'pw12345'})
        h.evaluate("() => startHost('NET4')"); h.wait_for_timeout(1500); g.evaluate("() => joinRoom('NET4')"); let_in(h)
        check('connected', wait_conn(h, g, 20, 'first') is not None)
        h.evaluate("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
        h.wait_for_timeout(2500); h.evaluate("() => userPlayPause()"); h.wait_for_timeout(1500); h.evaluate("() => userSeek(60)"); h.wait_for_timeout(3000)
        # the host's own player fails for a while: the partner must not be thrown back to 0:00
        block = {'on': True}
        def r403(route):
            if block['on'] and 'alt=media' in route.request.url: return route.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='Sorry')
            return route.fallback()
        h.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), r403)
        h.evaluate("() => { SH.askedFor = S.current.id; video.src = mediaUrl(S.current.id) + '&z=1'; video.load(); }")
        low = 999
        for i in range(24): h.wait_for_timeout(250); low = min(low, g.evaluate("() => P.time()"))
        check('host player failing: partner is not thrown back', low > 58, low)
        block['on'] = False; ok_ = False; t0 = time.time()
        while time.time() - t0 < 30 and not ok_: h.wait_for_timeout(500); x, y = h.evaluate(ST), g.evaluate(ST); ok_ = not x['paused'] and not y['paused'] and abs(x['t'] - y['t']) < 1 and x['t'] > 58
        check('then both go on together', ok_, (x['t'], y['t'], x['paused'], y['paused']))
        # the borrowed sign-in has run out and nobody can renew it: the library still opens, on the shared link
        def r401(route):
            if route.request.headers.get('authorization') == 'Bearer dead': return route.fulfill(status=401, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'}, content_type='application/json', body='{"error":{"code":401,"message":"Invalid Credentials"}}')
            if route.request.method == 'OPTIONS': return route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
            return route.fallback()
        g.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), r401)
        g.evaluate("() => { setAuthToken('dead'); S.path = [{ id: 'SHOWFOLDER01', name: 'x' }]; return renderLib(); }"); g.wait_for_timeout(1500)
        check('dead sign-in: folders still open', 'Season 1' in g.evaluate("() => $('#libList').textContent"), g.evaluate("() => $('#libList').textContent")[:120])
        # ... and when the host has a new one it is fetched and used
        h.evaluate("() => { window.DWDesktop = { getToken: async () => ({ token: 'live', exp: Date.now() + 3600e3 }) }; }"); seen = []
        g.on('request', lambda r: seen.append(r.headers.get('authorization')) if 'googleapis' in r.url else None)
        g.evaluate("() => { setAuthToken('dead'); S.authDead = null; S.path = [{ id: 'S1FOLDER0001', name: 'x' }]; return renderLib(); }"); g.wait_for_timeout(1500)
        check('new sign-in fetched from the host', g.evaluate("() => S.authToken") == 'live' and 'Bearer live' in seen, seen[-4:])
        # a third device joins the same room: it takes the place once, no tug of war
        s.evaluate("() => joinRoom('NET4')"); let_in(h); h.wait_for_timeout(9000)
        n1 = h.evaluate("() => S.peerName"); h.wait_for_timeout(9000); n2 = h.evaluate("() => S.peerName")
        check('another device takes over once and stays', n1 == 'Sister' and n2 == 'Sister' and s.evaluate(ST)['welcomed'], (n1, n2))
        check('the first one is told why and stops', g.evaluate("() => S.denied") and any('another device' in m for m in g.evaluate(MSGS)), g.evaluate(MSGS)[-1:])
        g.evaluate("() => { $('#leaveBtn').click(); }"); g.wait_for_timeout(500)
        check("leaving drops the host's sign-in", not g.evaluate("() => S.authToken"))
        check('no page errors', not h.errors and not g.errors and not s.errors, (h.errors, g.errors, s.errors))
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
