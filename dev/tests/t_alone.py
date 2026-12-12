import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    s.ev("() => { S.code = 'SOLO'; S.isHost = true; enterRoom(); }"); s.pg.wait_for_timeout(1500)
    s.ev("() => loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true)"); s.pg.wait_for_timeout(2500)
    s.ev("() => P.play()"); s.pg.wait_for_timeout(5000)
    print('pre', s.ev("() => S.preNext()"), 'cur', s.st()['cur'])
    s.ev("() => userSeek(600)"); s.pg.wait_for_timeout(3000)
    print('pre', s.ev("() => S.preNext()"))
    s.ev("() => userSeek(630)"); s.pg.wait_for_timeout(2000)
    print('nextEp visible', s.ev("() => { const b = document.querySelector('#nextEp'); return !!b && !b.hidden; }"))
    s.ev("() => userSeek(657)"); s.pg.wait_for_timeout(5000)
    print('upNext', s.st()['upNext']); s.pg.wait_for_timeout(11000)
    print('cur', s.st()['cur'], s.st()['paused'])
    errs(s); b.close()
