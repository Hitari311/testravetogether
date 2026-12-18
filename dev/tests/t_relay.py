import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# Android relay: a video from the relay that won't play falls back to the plain link at the same spot, no error note
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(30)"); d.wait(1500)
    h.ev("() => { S.lastGood = 30; video.src = location.origin + '/__dwdrive?id=' + S.current.id + '&t=x'; video.load(); }"); d.wait(4000)
    x = h.st(); e = h.ev("() => { const n = document.querySelector('#errNote'); return n && n.classList.contains('show') ? n.textContent : ''; }")
    src = h.ev("() => video.getAttribute('src')")
    check('fell back to the plain link at the same spot, still playing', '__dwdrive' not in src and 'alt=media' in src and 29 <= x['t'] <= 40 and not x['paused'] and not e, (src[:60], x['t'], x['paused'], e))
    check('remembered for this video', h.ev("() => S.noRelay.has('vidMovie00001') && !!S.relayErr"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
