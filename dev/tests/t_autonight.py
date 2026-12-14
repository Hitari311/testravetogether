import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# night mode by itself late at night (clock faked)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
CLOCK = "h => { const R = Date; window.__h = h; window.Date = class extends R { constructor(...a) { super(...(a.length ? a : [R.now()])); } getHours() { return a0(this) ? window.__h : super.getHours(); } }; function a0(x) { return true; } window.Date.now = () => R.now(); }"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.ev(CLOCK, 23); h.ev("() => { cfg.autoNight = true; autoNight(); }"); d.wait(2500)
    check('11 pm: night mode on by itself', h.ev("() => sndCfg().night") is True and h.ev("() => !!window.__snd.src"))
    h.ev("() => sndSet({ night: false }, true)"); h.ev("() => autoNight()"); d.wait(300)
    check('turned off by hand: stays off tonight', h.ev("() => sndCfg().night") is False)
    h.ev("() => { window.__h = 9; autoNight(); }"); d.wait(300)
    h.ev("() => { window.__h = 23; store.set('autoNightSkip', ''); autoNight(); }"); d.wait(300)
    check('next night: on again', h.ev("() => sndCfg().night") is True)
    h.ev("() => { window.__h = 8; autoNight(); }"); d.wait(300)
    check('morning: off again (it was the clock)', h.ev("() => sndCfg().night") is False)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
