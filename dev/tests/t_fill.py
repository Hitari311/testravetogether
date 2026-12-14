import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# ⤢ pinch out to fill the screen, pinch in for the whole picture (phones); the menu does the same
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    s = Page(b.new_context(has_touch=True, is_mobile=True, viewport={'width': 800, 'height': 360}), 'Solo', 800, 360)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000); s.ev("() => P.play()"); s.pg.wait_for_timeout(500)
    r = s.ev("() => { const r = video.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    cdp = s.pg.context.new_cdp_session(s.pg)
    def pinch(a, b_):
        cx, cy = r
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': cx - a, 'y': cy, 'id': 1}, {'x': cx + a, 'y': cy, 'id': 2}]})
        for i in range(1, 9):
            k = a + (b_ - a) * i / 8
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': cx - k, 'y': cy, 'id': 1}, {'x': cx + k, 'y': cy, 'id': 2}]}); s.pg.wait_for_timeout(30)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.pg.wait_for_timeout(500)
    fit = lambda: s.ev("() => getComputedStyle(video).objectFit")
    check('starts with the whole picture', fit() == 'contain', fit())
    pinch(40, 120)
    check('pinch out → fill', fit() == 'cover', fit())
    check('still playing, no menu', not s.ev("() => P.paused()") and s.ev("() => document.querySelector('#vmenu').hidden"))
    pinch(120, 40)
    check('pinch in → whole picture', fit() == 'contain', fit())
    s.ev("() => { const r = video.getBoundingClientRect(); video.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 50, clientY: r.top + 50})); }"); s.pg.wait_for_timeout(300)
    s.ev("() => (t => { const f = () => [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes(t)); if (!f()) { const s = [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes('Picture & fun')); if (s) s.click(); } return f(); })('Fill the screen').click()"); s.pg.wait_for_timeout(300)
    check('menu → fill', fit() == 'cover', fit())
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
