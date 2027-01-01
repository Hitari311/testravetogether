import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# phones: press and hold the video opens the player menu, and doesn't also play/pause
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
    print('coarse', s.ev("() => COARSE"))
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000); s.ev("() => P.play()"); s.pg.wait_for_timeout(800)
    r = s.ev("() => { const r = video.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    cdp = s.pg.context.new_cdp_session(s.pg)
    pt = [{'x': r[0], 'y': r[1]}]
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt}); s.pg.wait_for_timeout(900)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.pg.wait_for_timeout(600)
    m = s.ev("() => !document.querySelector('#vmenu').hidden && [...document.querySelectorAll('#vmenu button, #vmenu .vm-i, #vmenu div')].map(x => x.textContent).join('|')")
    check('hold opens the player menu', m and 'Sound' in m and 'Picture & fun' in m, str(m)[:200])
    check('still playing (the hold was not a tap)', not s.ev("() => P.paused()"))
    s.pg.screenshot(path='/tmp/pt/hold.png')
    s.ev("() => closeVmenu()"); s.pg.wait_for_timeout(400)
    # a quick tap shows the middle buttons and doesn't pause (more in t_midctl)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt}); s.pg.wait_for_timeout(80)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.pg.wait_for_timeout(900)
    check('a quick tap shows the buttons, still playing', not s.ev("() => P.paused()") and s.ev("() => document.querySelector('#stage').classList.contains('mid')"))
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
