import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => userPlayPause()"); d.wait(2000)
    for gap in (120, 300, 600):
        for n in (4,5):
            for i in range(n):
                (h if i%2 else g).ev("() => userPlayPause()"); d.wait(gap)
            d.wait(5000)
            a,b2=h.st(),g.st()
            print(f"gap={gap} n={n}: H t={a['t']} p={a['paused']} | G t={b2['t']} p={b2['paused']} diff={abs(a['t']-b2['t']):.2f}")
    errs(h,g); b.close()
