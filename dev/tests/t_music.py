import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; setMusic(true); loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1000); h.ev("() => userSeek(630)"); d.wait(3000)
    print('H', h.st()['cur'], h.st()['t'], 'nextEp', h.ev("() => { const b = document.querySelector('#nextEp'); return b && !b.hidden; }"), 'G', g.st()['t'])
    h.pg.screenshot(path='/tmp/pt/music.png')
    errs(h,g); b.close()
