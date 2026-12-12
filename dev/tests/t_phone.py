import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, (1300, 375))
    g.pg.set_viewport_size({'width': 375, 'height': 760})
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4', sub:'subS1E100001'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(2500)
    h.ev("() => { const i = document.querySelector('#chatIn'); i.value = 'hi! 12:00 https://youtu.be/dQw4w9WgXcQ'; sendChat(i); }"); d.wait(1000)
    g.ev("() => document.querySelectorAll('.tabs button').forEach(t => { if (/Chat/.test(t.textContent)) t.click(); })"); d.wait(600)
    g.pg.screenshot(path='/tmp/pt/phone.png')
    errs(h,g); b.close()
