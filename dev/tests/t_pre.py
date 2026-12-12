import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1500)
    print('pre before', h.ev("() => S.preNext()"))
    n0=len(h.drive)
    h.ev("() => userSeek(140)"); d.wait(3500)
    print('pre H', h.ev("() => S.preNext()"), 'G', g.ev("() => S.preNext()"))
    print('new drive calls', [u.split('/files')[1][:60] for u in h.drive[n0:]])
    d.wait(9000)
    s=h.st(); print('H upNext', s['upNext'])
    d.wait(11000)
    print('H', h.st()['cur'], 'G', g.st()['cur'])
    print('H subs', h.ev("() => [S.subName, !!S.subText]"), 'G subs', g.ev("() => [S.subName, !!S.subText]"))
    print('pre after', h.ev("() => S.preNext()"))
    errs(h,g); b.close()
