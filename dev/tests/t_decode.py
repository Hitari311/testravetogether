import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# a damaged bit of sound at 1:00 (decode error each time playback reaches it): reload, then step past it for both
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
BAD = """() => { window.__hits = 0; setInterval(() => {
  const t = video.currentTime; if (video.paused || t < 60 || t > 60.7 || window.__busy) return;
  window.__busy = true; window.__hits++;
  Object.defineProperty(video, 'error', { get: () => ({ code: 3, message: 'PIPELINE_ERROR_DECODE: Failed to send audio packet' }), configurable: true });
  video.pause(); video.dispatchEvent(new Event('error'));
  setTimeout(() => { delete video.error; window.__busy = false; }, 50);
}, 50); }"""
with sync_playwright() as p:
    b, h, g, d = duo(p)
    g.ev("() => { S.bypassPick = true; }")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(55)"); d.wait(1000)
    g.ev(BAD)
    d.wait(20000)
    x, y = h.st(), g.st()
    e = g.ev("() => { const n = document.querySelector('#errNote'); return n && n.classList.contains('show') ? n.textContent : ''; }")
    print('hits', g.ev("() => window.__hits"), 'msgs', y['msgs'][-2:])
    check('got past the damaged bit, both playing in sync, no error', not e and y['t'] > 62 and not y['paused'] and not x['paused'] and abs(x['t'] - y['t']) < 1.5, (e, x['t'], y['t'], y['paused']))
    check('says it skipped', any('Skipped a damaged bit' in m for m in y['msgs']), y['msgs'][-2:])
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
