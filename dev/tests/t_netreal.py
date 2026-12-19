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
          "const app = express(), srv = http.createServer(app); app.use('/', ExpressPeerServer(srv, { path: '/' })); srv.listen(9000, '127.0.0.1');")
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
    pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9000, path: '/', secure: false }); }")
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
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        hc, h = page(b, 'Hosty', {'roomPass': 'pw12345'})
        gc, g = page(b, 'Guesty', {'joinPass': 'pw12345'})
        h.evaluate("() => startHost('NET1')"); h.wait_for_timeout(1500)
        g.evaluate("() => joinRoom('NET1')")
        for i in range(20):
            h.wait_for_timeout(500)
            if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); break
        t = wait_conn(h, g, 20, 'first')
        check('they connect for real', t is not None, g.evaluate(ST))
        h.evaluate("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
        h.wait_for_timeout(3000); h.evaluate("() => P.play()"); h.wait_for_timeout(3000)
        check('playing together', g.evaluate(ST)['cur'] == 'vidMovie00001' and not g.evaluate(ST)['paused'], g.evaluate(ST))

        # 1. a frozen link (packet loss): the guest's side of the connection dies silently, the host's still says "open"
        g.evaluate("() => { const pc = S.conn.peerConnection; S.conn.send = () => {}; S.conn.dataChannel && (S.conn.dataChannel.onmessage = null); try { pc.close(); } catch (e) {} }")
        t = None; t0 = time.time(); h.wait_for_timeout(2000)
        t = wait_conn(h, g, 60, 'frozen')
        check('frozen link heals by itself', t is not None, (round(time.time() - t0), h.evaluate(ST), g.evaluate(ST)))
        h.wait_for_timeout(3000)
        a, z = h.evaluate(ST), g.evaluate(ST)
        check('still watching the same video in sync', a['cur'] == z['cur'] == 'vidMovie00001' and abs(a['t'] - z['t']) < 2, (a['t'], z['t']))

        # 2. the guest's internet is gone for 20 s (and their link with it)
        gc.set_offline(True); g.evaluate("() => { try { S.conn.peerConnection.close(); } catch (e) {} window.dispatchEvent(new Event('offline')); }")
        h.wait_for_timeout(20000)
        st = g.evaluate(ST); check('offline: still in the room, says no internet', st['room'] and ('internet' in st['status'].lower() or 'reconnect' in st['status'].lower()), st)
        t0 = time.time(); gc.set_offline(False); g.evaluate("() => window.dispatchEvent(new Event('online'))")
        t = wait_conn(h, g, 100, 'offline')
        check('internet back: reconnected', t is not None, (t, h.evaluate(ST), g.evaluate(ST)))

        # 3. the signalling server goes away for 15 s (as when both lose the internet), then a link drop
        srv.kill(); srv.wait(); h.wait_for_timeout(15000)
        st = h.evaluate(ST); check('server gone: host keeps the room', st['room'], st)
        srv = server(); h.wait_for_timeout(2000)
        g.evaluate("() => { try { S.conn.peerConnection.close(); } catch (e) {} }")
        t = wait_conn(h, g, 90, 'server')
        check('server back + link drop: reconnected', t is not None, (t, h.evaluate(ST), g.evaluate(ST)))

        # 4. the host's internet drops for 20 s
        hc.set_offline(True); h.evaluate("() => { try { S.conn.peerConnection.close(); } catch (e) {} window.dispatchEvent(new Event('offline')); }")
        h.wait_for_timeout(20000)
        check('host offline: still in its room', h.evaluate(ST)['room'], h.evaluate(ST))
        hc.set_offline(False); h.evaluate("() => window.dispatchEvent(new Event('online'))")
        t = wait_conn(h, g, 100, 'host offline')
        check('host back: reconnected', t is not None, (t, h.evaluate(ST), g.evaluate(ST)))
        # 5. a guest stuck half-way in (its link open, never let in) starts over by itself
        g.evaluate("() => { S.welcomed = false; S.connAt = Date.now() - 80000; __net.tick(true); }")
        t = wait_conn(h, g, 60, 'handshake')
        check('stuck before being let in: starts over and gets back in', t is not None, (t, h.evaluate(ST), g.evaluate(ST)))
        print('host errors', h.errors[:5]); print('guest errors', g.errors[:5])
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
