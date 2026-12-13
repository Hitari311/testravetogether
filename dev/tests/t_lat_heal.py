import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, latency=600)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    h.ev("() => { S.rtt = 1200; }"); g.ev("() => { S.rtt = 1200; }")
    d.wait(3000); h.ev("() => userPlayPause()"); d.wait(2000)
    g.ev("() => userSeek(40)")
    for i in range(10):
        d.wait(2000); a, c = h.st(), g.st()
        print(f"{(i+1)*2:3}s diff={a['t']-c['t']:+.2f} rate={g.ev('()=>video.playbackRate'):.3f} rtt={g.ev('()=>S.rtt')}")
    b.close()
