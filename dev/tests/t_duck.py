import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# the movie gets quieter while the partner talks on the mic (their voice stream is faked with a tone that starts and stops)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
VOICE = """() => { const c = new AudioContext(); const o = c.createOscillator(); o.frequency.value = 220; const gn = c.createGain(); gn.gain.value = 0;
  const dst = c.createMediaStreamDestination(); o.connect(gn); gn.connect(dst); o.start();
  window.__talk = on => { gn.gain.value = on ? 0.5 : 0; }; document.querySelector('#voiceOut').srcObject = dst.stream; S.peerMic = true; }"""
VOL = "() => ({v: +video.volume.toFixed(2), f: +window.__duck.f.toFixed(2), talking: window.__duck.talking, glow: !!document.querySelector('#people .av-peer.talking'), lvl: +window.__duck.level.toFixed(3)})"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(1000)
    g.ev(VOICE); g.ev("() => setVolume(80, false)"); d.wait(800)
    x = g.ev(VOL); check('silent mic: full volume', x['v'] == 0.8 and not x['talking'], x)
    g.ev("() => __talk(true)"); d.wait(1200)
    x = g.ev(VOL); check('talking: movie lowered', abs(x['v'] - 0.8 * 0.35) < 0.02 and x['talking'], x)
    print('peer avatar present', g.ev("() => !!document.querySelector('#people .av-peer')"))
    g.ev("() => setVolume(60, false)"); d.wait(300)
    x = g.ev(VOL); check('volume change while lowered keeps the lowering', abs(x['v'] - 0.6 * 0.35) < 0.02, x)
    g.ev("() => __talk(false)"); d.wait(500)
    x = g.ev(VOL); check('short pause between words: still lowered', x['f'] < 0.5, x)
    d.wait(2500)
    x = g.ev(VOL); check('stopped talking: back to full', x['v'] == 0.6 and not x['talking'], x)
    hs, gs = h.st(), g.st(); check('playback unaffected', not hs['paused'] and not gs['paused'] and abs(hs['t'] - gs['t']) < 1, (hs['t'], gs['t']))
    # setting off
    g.ev("() => { cfg.duck = false; }"); g.ev("() => __talk(true)"); d.wait(1200)
    x = g.ev(VOL); check('setting off: not lowered (glow still shows)', x['v'] == 0.6 and x['talking'], x)
    g.ev("() => { cfg.duck = true; }"); d.wait(1000)
    # safety net: talking "all the time" for 2 minutes -> gives up, says so
    g.ev("() => { window.__duck.hist = new Array(1199).fill(1); }"); d.wait(1800)
    x = g.ev(VOL); m = g.st()['msgs'][-1]
    check('always loud → gives up and says so', x['f'] == 1 and x['v'] == 0.6 and 'mic seems to hear' in m, (x, m))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
