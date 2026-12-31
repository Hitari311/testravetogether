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
          "const app = express(), srv = http.createServer(app); app.use('/', ExpressPeerServer(srv, { path: '/' })); srv.listen(9001, '127.0.0.1');")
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
    pg.evaluate("() => { Object.assign(PEER_OPTS, { host: '127.0.0.1', port: 9001, path: '/', secure: false }); }")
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
LEVEL = """async () => { const s = $('#shareVid').srcObject; if (!s) return null; const ctx = new AudioContext(); await ctx.resume(); const src = ctx.createMediaStreamSource(s), sp = ctx.createChannelSplitter(2), a = [ctx.createAnalyser(), ctx.createAnalyser()]; src.connect(sp); a.forEach((x, k) => { x.fftSize = 8192; sp.connect(x, k); });
  await new Promise(r => setTimeout(r, 1500)); const f = a.map(x => { const b = new Float32Array(8192); x.getFloatTimeDomainData(b); return +Math.sqrt(b.reduce((p, v) => p + v * v, 0) / 8192).toFixed(4); }); const st = s.getAudioTracks()[0].getSettings(); ctx.close(); return { rms: f, ch: st.channelCount }; }"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        H.VID = 'vstereo.mp4'
        hc, h = page(b, 'Hosty', {'roomPass': 'pw12345'})
        gc, g = page(b, 'Guesty', {'joinPass': 'pw12345'})
        h.evaluate("() => startHost('NET3')"); h.wait_for_timeout(1500); g.evaluate("() => joinRoom('NET3')")
        for i in range(20):
            h.wait_for_timeout(500)
            if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); break
        check('connected', wait_conn(h, g, 20, 'first') is not None)
        h.evaluate("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
        h.wait_for_timeout(2500); h.evaluate("() => P.play()"); h.wait_for_timeout(1000)
        h.evaluate("() => shareStart('video')"); h.wait_for_timeout(5000)
        x = g.evaluate(LEVEL); check('sound arrives, in stereo (only the left side plays in this file)', x and x['rms'][0] > 0.03 and x['rms'][1] < x['rms'][0] / 5, x)
        h.evaluate("() => setVolume(10, false)"); h.wait_for_timeout(500); y = g.evaluate(LEVEL); check('host turns their own volume down: partner hears the same', y and y['rms'][0] > x['rms'][0] * 0.7, y)
        h.evaluate("() => setVolume(10, true)"); h.wait_for_timeout(500); y = g.evaluate(LEVEL); check('host mutes: partner still hears it', y and y['rms'][0] > x['rms'][0] * 0.7, y)
        h.evaluate("() => { setVolume(100, false); sndSet({ boost: 2 }, true); }"); h.wait_for_timeout(2500); y = g.evaluate(LEVEL); check('host uses volume boost: partner still hears it', y and y['rms'][0] > 0.03, y)
        h.evaluate("() => sndSet({ boost: 1 }, true)")
        s = h.evaluate("async () => { const r = await SH.out.peerConnection.getStats(); let o = null; r.forEach(x => { if (x.type === 'outbound-rtp' && x.kind === 'video') o = { w: x.frameWidth, h: x.frameHeight, fps: x.framesPerSecond, lim: x.qualityLimitationReason, codec: x.codecId }; }); return o; }"); print('video', s)
        check('no page errors', not h.errors and not g.errors, (h.errors, g.errors))
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
