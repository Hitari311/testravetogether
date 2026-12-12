import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(500)
    h.ev("() => userSeek(30)"); d.wait(1500)
    print('skipIntro visible', h.ev("() => { const b = document.querySelector('#skipIntro'); return !!b && !b.hidden; }"))
    h.pg.keyboard.press('s'); d.wait(1500); print('after S', h.st()['t'])
    h.ev("() => userSeek(630)"); d.wait(2000); h.pg.keyboard.press('s'); d.wait(2500)
    print('after S in credits', h.st()['cur'], g.st()['cur'])
    errs(h,g); b.close()
