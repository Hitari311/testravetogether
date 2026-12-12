import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, (1300, 375))
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1000)
    h.ev("() => userSeek(630)"); d.wait(2500)
    for pg in (h,g): print(pg.name, pg.ev("() => { const b = document.querySelector('#nextEp'); return b ? [b.hidden, b.textContent, b.title] : null }"))
    g.pg.screenshot(path='/tmp/pt/nextep375.png')
    g.ev("() => document.querySelector('#nextEp').click()"); d.wait(2500)
    print('H', h.st()['cur'], 'G', g.st()['cur'])
    print('btn after', h.ev("() => document.querySelector('#nextEp').hidden"))
    errs(h,g); b.close()
