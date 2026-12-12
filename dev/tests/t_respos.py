import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    g.ev("() => store.set('pos', {vidMovie00001: {t: 95, d: 150, at: Date.now()}})")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(1500); h.ev("() => userPlayPause()"); d.wait(5000)
    print(g.st()['msgs'][-1], g.ev("() => [...document.querySelectorAll('#msgs .sys button')].map(b=>b.textContent)"))
    g.ev("() => [...document.querySelectorAll('#msgs .sys button')].pop().click()"); d.wait(2000)
    print('H', h.st()['t'], 'G', g.st()['t'])
    errs(h,g); b.close()
