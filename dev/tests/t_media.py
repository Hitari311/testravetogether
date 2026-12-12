import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    g.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }"); d.wait(2500); h.ev("() => P.play()"); d.wait(1000)
    g.ev("() => __dwMedia('toggle')"); d.wait(800); print('toggle ->', h.st()['paused'], g.st()['paused'])
    g.ev("() => __dwMedia('toggle')"); d.wait(800); print('toggle ->', h.st()['paused'], g.st()['paused'])
    g.ev("() => __dwMedia('next')"); d.wait(2500); print('next ->', h.st()['cur'], g.st()['cur'])
    d.wait(1000); g.ev("() => __dwMedia('prev')"); d.wait(2500); print('prev ->', h.st()['cur'], g.st()['cur'])
    errs(h,g); b.close()
