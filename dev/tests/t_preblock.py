import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'; H.BLOCKED.add('vidS1E200001')
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1000); h.ev("() => userSeek(140)"); d.wait(4000)
    print([m[:150] for m in h.st()["msgs"]]); print([m[:150] for m in g.st()["msgs"]])
    errs(h,g); b.close()
