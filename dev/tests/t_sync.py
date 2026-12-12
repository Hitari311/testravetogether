import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
def show(tag,h,g):
    a,b=h.st(),g.st(); print(f"{tag:22} H t={a['t']:6} p={a['paused']!s:5} | G t={b['t']:6} p={b['paused']!s:5} diff={abs(a['t']-b['t']):.2f}")
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => userPlayPause()"); d.wait(2000); show('host play',h,g)
    g.ev("() => userPlayPause()"); d.wait(1500); show('guest pause',h,g)
    g.ev("() => userSeek(60)"); d.wait(1500); show('guest seek 60 paused',h,g)
    g.ev("() => userPlayPause()"); d.wait(2000); show('guest play',h,g)
    h.ev("() => userSeek(100)"); d.wait(2000); show('host seek 100',h,g)
    g.ev("() => { video.currentTime += 3; }"); d.wait(9000); show('guest drift +3 heal',h,g)
    h.ev("() => setRate(1.5)"); d.wait(2500); show('rate 1.5',h,g); print('rates', h.ev("()=>video.playbackRate"), g.ev("()=>video.playbackRate"))
    h.ev("() => setRate(1)"); 
    # rapid toggles
    for i in range(5):
        (h if i%2 else g).ev("() => userPlayPause()"); d.wait(120)
    d.wait(2500); show('rapid toggles',h,g)
    # guest leaves and rejoins mid
    errs(h,g); b.close()
