import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    load = "() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4', sub:'subS1E100001', subName:'matching subtitles'}, true); S.bypassPick=false; }"
    h.ev(load); d.wait(2500)
    h.ev("() => setSubOffset(1.5, true)"); d.wait(500); print('set', h.ev("() => S.subOffset"), g.ev("() => S.subOffset"))
    h.ev("() => stopPlayback(true)"); d.wait(800); h.ev(load); d.wait(3000)
    print('reloaded', h.ev("() => S.subOffset"), g.ev("() => S.subOffset"))
    errs(h,g); b.close()
