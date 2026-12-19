import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 📡 stream to the partner (the WebRTC call is faked: the harness has no PeerJS)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
FAKEPEER = """() => { window.__calls = []; const real = S.peer; S.peer = { destroyed: false, __shareHooked: true, call: (id, st, o) => { const c = { metadata: o.metadata, peerConnection: null, on() {}, close() { c.closed = true; } }; window.__calls.push({ st, o, c }); return c; } };
  if (!S.conn.peer) S.conn.peer = 'x'; }"""
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(40)"); d.wait(1500)
    h.ev(FAKEPEER)
    h.ev("() => { const r = video.getBoundingClientRect(); video.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 50, clientY: r.top + 50})); }"); d.wait(200)
    items = h.ev("() => [...document.querySelectorAll('#vmenu button')].map(b => b.textContent).filter(t => t.includes('Stream') || t.includes('screen'))")
    check('menu offers streaming', any('Stream this video' in t for t in items), items)
    h.ev("() => [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes('Stream this video')).click()"); d.wait(4000)
    c = h.ev("() => window.__calls.map(x => [x.o.metadata.kind, x.st.getVideoTracks().length, x.st.getAudioTracks().length])")
    check('host sends the player as a stream (picture + sound)', len(c) >= 1 and c[-1][0] == 'screen' and c[-1][1] == 1, c)
    x = h.st(); check('host keeps playing at its spot', not x['paused'] and x['t'] > 40, x['t'])
    check('chip shows', h.ev("() => !document.querySelector('#shareChip').hidden"))
    gm = g.st()['msgs'][-1]; check('partner told', 'streaming the video to you' in gm, gm)
    # partner side: a stream arrives (a canvas stands in for it)
    g.ev("""() => { const cv = document.createElement('canvas'); cv.width = 320; cv.height = 180; const gx = cv.getContext('2d'); setInterval(() => { gx.fillStyle = '#'+Math.floor(Math.random()*16777215).toString(16).padStart(6,'0'); gx.fillRect(0,0,320,180); }, 100);
      const st = cv.captureStream(15); let cb = null; const call = { metadata: { kind: 'screen', mode: 'video' }, on(ev, f) { if (ev === 'stream') cb = f; }, close() {} }; shareInStart(call); cb(st); }""")
    d.wait(1500)
    y = g.ev("() => [!document.querySelector('#shareView').hidden, !!document.querySelector('#shareVid').srcObject, video.getAttribute('src'), S.streamIn]")
    check('partner shows the stream, own player emptied', y[0] and y[1] and not y[2] and y[3], y)
    # the partner's own (empty) player doesn't steer the host
    d.wait(4000); x = h.st(); check('host not dragged back by the partner', not x['paused'] and x['t'] > 44, x['t'])
    # partner controls
    g.ev("() => [...document.querySelectorAll('#shareBar button')].find(b => b.title === 'Play / pause').click()"); d.wait(800)
    check('⏯ on the partner pauses the host', h.ev("() => P.paused()"))
    t0 = h.ev("() => P.time()")
    g.ev("() => [...document.querySelectorAll('#shareBar button')].find(b => b.title === 'Back 10 s').click()"); d.wait(800)
    t1 = h.ev("() => P.time()"); check('⏪ moves the host back 10 s', abs((t0 - t1) - 10) < 1.5, (t0, t1))
    # host stops
    h.ev("() => shareStop()"); d.wait(2500)
    y = g.ev("() => [document.querySelector('#shareView').hidden, S.streamIn, (video.getAttribute('src') || '').includes('alt=media')]")
    check('stop: partner back on its own player', y == [True, False, True], y)
    d.wait(4000); x, z = h.st(), g.st()
    check('and in sync again', z['cur'] == x['cur'] and abs(x['t'] - z['t']) < 1.5, (x['t'], z['t']))
    errs(h, g); b.close()
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev(FAKEPEER); d.wait(1200)
    check('top bar button shows when connected', h.ev("() => !document.querySelector('#shareTopBtn').hidden"))
    h.ev("() => $('#shareTopBtn').click()"); d.wait(300)
    it = h.ev("() => [...document.querySelectorAll('#vmenu button')].map(b => b.textContent)"); check('it opens the stream choices', any('Stream this video' in t for t in it), it)
    h.ev("() => [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes('Stream this video')).click()"); d.wait(4000)
    check('streaming, button says stop', h.ev("() => !!SH.mode && $('#shareTopBtn').textContent.includes('Stop stream')"))
    h.ev("() => $('#shareTopBtn').click()"); d.wait(500)
    check('button stops it', h.ev("() => !SH.mode"))
    h.pg.screenshot(path='/tmp/pt/sharebtn.png', clip={'x': 0, 'y': 0, 'width': 1300, 'height': 60})
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
