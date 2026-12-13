import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(37)"); d.wait(5000)
    print("upnext", h.st()["upNext"]); h.pg.evaluate("() => document.activeElement && document.activeElement.blur()"); h.pg.keyboard.press("Enter"); d.wait(2500)
    print('after', h.st()['upNext'], g.st()['upNext'], h.st()['cur'])
    h.ev("() => loadFile({kind:'drive', id:'vidS1E200001', name:'Show.S01E02.mp4'}, true)"); d.wait(500)
    print('pick', h.ev("() => S.pick && S.pick.by"), 'back ->', h.ev("() => __dwBack()")); d.wait(800)
    print('after', h.ev("() => S.pick"), g.ev("() => S.pick"))
    errs(h,g); b.close()
