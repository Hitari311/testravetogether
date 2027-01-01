import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# phones: a tap shows −10 / pause / +10 in the middle instead of pausing at once
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and bool(cond)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for w, h in ((390, 800), (800, 360)):
        print('---', w, h)
        s = Page(b.new_context(has_touch=True, is_mobile=True, viewport={'width': w, 'height': h}), 'Solo', w, h)
        s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
        s.pg.wait_for_timeout(2000); s.ev("() => P.play()"); s.pg.wait_for_timeout(4200)
        paused = lambda: s.ev("() => P.paused()")
        vis = lambda: s.ev("() => +getComputedStyle(document.querySelector('#midCtl')).opacity > .9")
        bar = lambda: s.ev("() => +getComputedStyle(document.querySelector('#ctl')).opacity > .9")
        def tap(sel=None, fx=.5, fy=.5, wait=700):
            x, y = s.ev("([q, fx, fy]) => { const r = document.querySelector(q || '#stage').getBoundingClientRect(); return [r.left + r.width * fx, r.top + r.height * fy]; }", [sel, fx, fy])
            s.pg.touchscreen.tap(x, y); s.pg.wait_for_timeout(wait)
        check('hidden while playing', not vis() and not bar())
        tap(); check('a tap shows the buttons and does not pause', vis() and bar() and not paused())
        s.pg.screenshot(path=f'/tmp/pt/mid_{w}.png')
        tap(fx=.12, fy=.25); check('a tap beside them hides them', not vis() and not bar() and not paused())
        tap(); s.pg.wait_for_timeout(3000); check('they go away by themselves', not vis() and not bar() and not paused())
        tap(); tap('#midPlay'); check('the pause button pauses', paused() and vis())
        s.pg.wait_for_timeout(3500); check('they stay while paused', vis() and paused())
        s.pg.screenshot(path=f'/tmp/pt/midp_{w}.png')
        tap(fx=.12, fy=.25); check('paused: can be tapped away', not vis() and paused())
        tap(); tap('#midPlay', wait=300); check('play again', not paused())
        s.pg.wait_for_timeout(1700); check('gone soon after play', not vis() and not bar())
        t = s.ev("() => P.time()"); tap(wait=300); tap('#midFwd', wait=300); check('+10', 9 < s.ev("() => P.time()") - t < 13 and not paused())
        t = s.ev("() => P.time()"); tap('#midBack', wait=300); check('-10', -11 < s.ev("() => P.time()") - t < -7)
        s.pg.wait_for_timeout(3600); check('hide after use', not vis())
        t = s.ev("() => P.time()"); tap(fx=.9, wait=60); tap(fx=.9, wait=500); check('double tap on the side still jumps', 9 < s.ev("() => P.time()") - t < 13 and not paused())
        s.pg.wait_for_timeout(3600)
        tap(); tap('#playBtn'); check('bar button still pauses', paused()); tap('#playBtn'); s.pg.wait_for_timeout(1500)
        check('bar hides after a bar button was used', not bar() and not paused())
        s.ev("() => setBarLock(true)"); tap(); check('locked: nothing', not vis() and not paused()); s.ev("() => setBarLock(false)")
        s.ev("() => document.querySelector('#fsBtn').click()"); s.pg.wait_for_timeout(3800)
        for chat in (1, 0):
            if not chat: s.ev("() => document.querySelector('#fsChatBtn').click()"); s.pg.wait_for_timeout(3500)
            tap(fx=.1, fy=.3); s.pg.screenshot(path=f'/tmp/pt/midfs_{w}_{chat}.png')
            hit = s.ev("() => ['midBack','midPlay','midFwd'].map(i => { const r = document.getElementById(i).getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2); return !!(e && e.closest('#' + i)); })")
            check(f'full screen, chat {chat}: shown, all reachable', vis() and all(hit) and s.ev("() => !!document.fullscreenElement"), hit)
            s.pg.wait_for_timeout(3600)
        errs(s)
    # mouse: a click still plays/pauses at once
    s = Page(b.new_context(), 'PC', 1200, 800)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000); s.ev("() => P.play()"); s.pg.wait_for_timeout(800)
    s.pg.click('#video'); s.pg.wait_for_timeout(300)
    check('mouse click pauses as before, no middle buttons', s.ev("() => P.paused()") and s.ev("() => +getComputedStyle(document.querySelector('#midCtl')).opacity") == 0)
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
