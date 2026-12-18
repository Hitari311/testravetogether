import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# locked player: mouse moves don't lift the subtitles, Space doesn't pause; L unlocks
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
    h.ev("() => applySubText('WEBVTT\\n\\n00:00:00.500 --> 00:02:00.000\\nline', 'x')"); d.wait(300)
    h.pg.click('#fsBtn'); d.wait(800)
    h.pg.keyboard.press('l'); d.wait(4000)
    y0 = h.ev("() => document.querySelector('#subBox').getBoundingClientRect().bottom")
    for i in range(5): h.pg.mouse.move(300 + i * 40, 300); d.wait(100)
    d.wait(400)
    y1 = h.ev("() => document.querySelector('#subBox').getBoundingClientRect().bottom")
    check('locked: subtitles stay put when the mouse moves', abs(y1 - y0) < 2, (y0, y1))
    h.pg.keyboard.press('Space'); d.wait(600)
    check('locked: Space does not pause', not h.ev("() => P.paused()"))
    h.pg.keyboard.press('l'); d.wait(300); h.pg.keyboard.press('Space'); d.wait(600)
    check('unlocked: Space pauses again', h.ev("() => P.paused()"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
