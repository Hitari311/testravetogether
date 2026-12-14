import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# phones: swiping up on the right side past 100% goes into the volume boost (Drive videos)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    s = Page(b.new_context(has_touch=True, is_mobile=True), 'Solo', 390, 800)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000); s.ev("() => P.play()"); s.pg.wait_for_timeout(500)
    s.ev("() => setVolume(80, false)")
    r = s.ev("() => { const r = document.querySelector('#stage').getBoundingClientRect(); return [r.left + r.width * 0.85, r.top, r.height]; }")
    cdp = s.pg.context.new_cdp_session(s.pg)
    def swipe(y0, y1, steps=12):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': y0}]})
        for i in range(1, steps + 1):
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': r[0], 'y': y0 + (y1 - y0) * i / steps}]}); s.pg.wait_for_timeout(80)
        hud = s.ev("() => [document.querySelector('#gestHud').className, document.querySelector('#gestHud .pc').textContent]")
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.pg.wait_for_timeout(2500)
        return hud
    hud = swipe(r[1] + r[2] * 0.45, r[1] - r[2] * 0.1)  # 85% of the height up: 80% → 100% and on into the boost
    st = s.ev("() => [store.get('vol').v, sndCfg().boost, !!window.__snd.src]")
    print(hud, st)
    check('swipe past the top → boost', st[0] == 100 and st[1] > 1.5 and st[2] and 'boost' in hud[0] and 'boost' in hud[1], (hud, st))
    check('a slow swipe does not open the long-press menu', s.ev("() => document.querySelector('#vmenu').hidden"))
    hud = swipe(r[1] + r[2] * 0.3, r[1] + r[2] * 1.1)  # back down
    st = s.ev("() => [store.get('vol').v, sndCfg().boost]")
    check('swipe down → boost off, volume lower', st[1] == 1 and st[0] < 100, (hud, st))
    check('still playing', not s.ev("() => P.paused()"))
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
