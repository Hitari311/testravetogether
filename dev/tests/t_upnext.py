import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1500)
    n0=len(h.drive)
    h.ev("() => userSeek(36)"); d.wait(2000)
    print('drive calls during play before end:', [u.split('?')[0][-30:]+'?'+u.split('?')[1][:40] for u in h.drive[n0:]])
    t0=time.time()
    while time.time()-t0<12:
        d.wait(100)
        s=h.st()
        if s['upNext']: print('upnext after %.1fs past seek'%(time.time()-t0), s['upNext']); break
    print('G', g.st()['upNext'])
    d.wait(11000)
    print('H', h.st()); print('G', g.st())
    errs(h,g); b.close()
