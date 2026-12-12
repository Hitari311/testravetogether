import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    d.wait(1500)
    print('host lib items', h.ev("() => [...document.querySelectorAll('#libList .item')].map(e=>e.textContent.trim().slice(0,40))"))
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500)
    h.ev("() => P.play && P.play()")
    d.wait(3000)
    print('H', h.st()); print('G', g.st())
    errs(h,g)
    b.close()
