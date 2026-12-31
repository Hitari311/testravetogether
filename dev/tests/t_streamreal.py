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
        refuse = {'on': False}
        def r403(route):
            if refuse['on'] and 'alt=media' in route.request.url: return route.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='<html>Sorry</html>')
            return route.fallback()
        g.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), r403)
        h.evaluate("() => startHost('NET2')"); h.wait_for_timeout(1500)
        g.evaluate("() => joinRoom('NET2')")
        for i in range(20):
            h.wait_for_timeout(500)
            if h.evaluate("() => !$('#joinAsk').hidden"): h.click('#jaAllow'); break
        check('they connect for real', wait_conn(h, g, 20, 'first') is not None)
        refuse['on'] = True  # Drive never lets the partner in, subtitles included
        h.evaluate("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
        h.wait_for_timeout(2500); h.evaluate("v => { applySubText(v, 'subs'); P.play(); }", VTT)
        t0 = time.time(); on = False
        while time.time() - t0 < 60 and not on: h.wait_for_timeout(500); on = g.evaluate("() => !!S.streamIn && $('#shareVid').videoWidth > 0")
        check(f'Drive refuses: the stream starts by itself ({time.time() - t0:.0f} s)', on, h.evaluate(MSGS)[-3:])
        g.wait_for_timeout(5000)
        check('picture is moving', g.evaluate("async () => { const v = $('#shareVid'), a = v.currentTime; await new Promise(r => setTimeout(r, 1500)); return v.currentTime - a > 0.8 && !v.paused; }"))
        check('sound track arrives', g.evaluate("() => $('#shareVid').srcObject.getAudioTracks().length") == 1)
        check('no Drive error left over the picture', not g.evaluate("() => ['#errNote', '#bufferNote', '#tapToPlay'].some(q => $(q) && $(q).classList.contains('show')) || !$('#slowNote').hidden"))
        same = 0
        for i in range(8):
            h.wait_for_timeout(700); a, c = h.evaluate(SUB), g.evaluate(SUB); same += bool(a) and a == c
        check('subtitles on the stream, same line as the host', same >= 6, (same, a, c))
        check('and really visible on top of it', g.evaluate(VIS))
        g.screenshot(path='/tmp/pt/stream_subs.png')
        h.evaluate("() => userSeek(100)"); h.wait_for_timeout(2500)
        a, c = both(h, g); check('after a jump', a == c and 'Line 10' in c, (a, c))
        h.evaluate("() => userPlayPause()"); h.wait_for_timeout(1500)
        a, c = both(h, g); check('while paused', a == c and c, (a, c)); h.evaluate("() => userPlayPause()")
        h.evaluate("() => setSubOffset(-20, true)"); h.wait_for_timeout(1500)
        a, c = both(h, g); check('host changes the timing', a == c and c, (a, c)); h.evaluate("() => setSubOffset(0, true)")
        g.evaluate("() => $('#shareCc').click()"); g.wait_for_timeout(600); check('partner can hide them', g.evaluate(SUB) == '')
        g.evaluate("() => $('#shareCc').click()"); g.wait_for_timeout(600); check('and show them', g.evaluate(SUB) != '')
        # the partner's own subtitles (just for them) follow the film
        g.evaluate("v => { S.subShared = false; S.subText = v; S.subCues = parseVtt(v); }", VTT.replace('Line', 'Mine')); g.wait_for_timeout(2500)
        a, c = h.evaluate(SUB), g.evaluate(SUB); na, nc = int(a.split()[-1]), int(c.split()[-1]) if c else -99
        check('own subtitles follow the film', 'Mine' in c and abs(na - nc) <= 2, (a, c)); g.evaluate("() => clearSubs()")
        g.evaluate("() => setVolume(30, false)"); g.wait_for_timeout(200); check('volume works on the stream', g.evaluate("() => Math.abs($('#shareVid').volume - 0.3) < 0.01 && !$('#shareVid').muted"))
        g.evaluate("() => $('#fsBtn').click()"); g.wait_for_timeout(1500)
        check('full screen: subtitles still there', g.evaluate("() => !!document.fullscreenElement && document.fullscreenElement.contains($('#subBox')) && document.fullscreenElement.contains($('#shareView'))") and g.evaluate(VIS))
        g.screenshot(path='/tmp/pt/stream_fs.png'); g.evaluate("() => document.exitFullscreen()")
        # keys and time links on the watching side control the film for both
        g.wait_for_timeout(800); g.evaluate("() => document.activeElement && document.activeElement.blur()"); g.keyboard.press('Space'); g.wait_for_timeout(1500)
        check('Space on the watching side pauses the film', h.evaluate("() => P.paused()") and g.evaluate("() => P.paused()")); g.keyboard.press('Space'); g.wait_for_timeout(1000)
        g.evaluate("() => userSeek(50)"); g.wait_for_timeout(2500); x, y = h.evaluate(ST), g.evaluate(ST)
        check('a time link on the watching side jumps the film', 50 <= x['t'] < 56 and abs(x['t'] - y['t']) < 1 and not x['paused'], (x['t'], y['t']))
        # the line drops for a while: the stream comes back by itself
        n = h.evaluate("() => { S.conn.close(); return 1; }")
        t = wait_conn(h, g, 40, 'again'); t0 = time.time(); back = False
        while time.time() - t0 < 40 and not back: h.wait_for_timeout(500); back = g.evaluate("() => !!S.streamIn && $('#shareVid').videoWidth > 0")
        check(f'connection dropped: back together, stream back ({time.time() - t0:.0f} s)', t is not None and back); g.wait_for_timeout(3000)
        # everything that shows over a video shows over the stream too, and the normal controls run it
        TOP = "q => { const e = $(q); if (!e || e.hidden) return false; const r = e.getBoundingClientRect(); const x = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!x && (x === e || e.contains(x)); }"
        g.mouse.move(300, 300); g.wait_for_timeout(300)
        check('play button on top and shows the film time', g.evaluate(TOP, '#playBtn') and not g.evaluate("() => $('#timeTxt').textContent.startsWith('0:00')"), g.evaluate("() => $('#timeTxt').textContent"))
        g.click('#playBtn'); g.wait_for_timeout(1200); check('it pauses the film', h.evaluate("() => P.paused()")); g.click('#playBtn'); g.wait_for_timeout(1000)
        box = g.evaluate("() => { const r = $('#seek').getBoundingClientRect(); return [r.left, r.top + r.height / 2, r.width]; }"); g.mouse.click(box[0] + box[2] * 0.6, box[1]); g.wait_for_timeout(2000)
        check('seek bar moves the film', abs(h.evaluate("() => P.time()") - 92) < 5, h.evaluate("() => P.time()"))
        g.mouse.click(300, 250); g.wait_for_timeout(1200); check('clicking the picture pauses it', h.evaluate("() => P.paused()")); g.mouse.click(300, 250); g.wait_for_timeout(1000)
        h.evaluate("() => loadFile({kind:'drive', id:'vidS1E200001', name:'Show.S01E02.mp4'}, true)"); g.wait_for_timeout(900)
        check("the partner's pick card can be tapped", g.evaluate(TOP, '#pickBar')); g.screenshot(path='/tmp/pt/stream_pick.png'); h.evaluate("() => cancelPick(true)"); g.wait_for_timeout(500)
        g.evaluate("() => { setRate(1.5); send({ type: 'rate', r: 1.5 }); }"); g.wait_for_timeout(700); check('speed button works', h.evaluate("() => video.playbackRate") == 1.5); g.evaluate("() => { setRate(1); send({ type: 'rate', r: 1 }); }"); g.wait_for_timeout(500)
        check('chip to stop watching', g.evaluate("() => !$('#shareChip').hidden"))
        # next video while streaming
        h.evaluate("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }"); h.wait_for_timeout(2000)
        h.evaluate("v => { applySubText(v, 'subs'); P.play(); }", VTT); h.wait_for_timeout(7000)
        a, c = both(h, g)
        check('next video: stream and subtitles go on', g.evaluate("async () => { const v = $('#shareVid'), a = v.currentTime; await new Promise(r => setTimeout(r, 1500)); return !!S.streamIn && v.currentTime - a > 0.8; }") and a == c and c, (a, c))
        # stopped by hand: Drive works again for the partner, and the stream isn't forced back
        refuse['on'] = False; h.evaluate("() => $('#shareTopBtn').click()"); h.wait_for_timeout(6000)
        x, y = h.evaluate(ST), g.evaluate(ST)
        check('stopped: partner back on Drive, together', not g.evaluate("() => !!S.streamIn") and y['cur'] == x['cur'] and abs(x['t'] - y['t']) < 1.5, (x['t'], y['t']))
        g.evaluate("() => { SH.askedFor = null; askStream(S.current); }"); h.wait_for_timeout(2000)
        check('not streamed again after being stopped', not h.evaluate("() => !!SH.mode"))
        check('no page errors', not h.errors and not g.errors, (h.errors, g.errors))
        b.close()
finally:
    srv.kill()
print('ALL PASS' if ok else 'SOME FAILED')
