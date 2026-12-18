import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# full screen: a picture opened from the mini chat shows inside the full-screen view, and goes back afterwards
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
    d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.pg.click('#fsBtn'); d.wait(800)
    fs = h.ev("() => !!document.fullscreenElement")
    print('fullscreen element', fs)
    h.ev("() => { const src = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='; $('#lightImg').src = src; $('#lightbox').hidden = false; }"); d.wait(300)
    inside = h.ev("() => document.fullscreenElement && document.fullscreenElement.contains($('#lightbox'))")
    vis = h.ev("() => { const r = $('#lightbox').getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width / 2, r.top + 5); return !!e && (e.id === 'lightbox' || e.id === 'lightImg'); }")
    check('picture shows over the full-screen video', fs and inside and vis, (fs, inside, vis))
    h.ev("() => $('#lightbox').click()"); d.wait(300)
    check('closed: back where it was', h.ev("() => $('#lightbox').parentNode === document.body && $('#lightbox').hidden"))
    h.ev("() => { $('#lightbox').hidden = false; }"); d.wait(200); h.ev("() => document.exitFullscreen()"); d.wait(600)
    check('full screen ends: back in the page', h.ev("() => $('#lightbox').parentNode === document.body"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
