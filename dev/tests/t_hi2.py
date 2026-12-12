import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    s.ev("() => { S.code='X'; S.isHost=true; enterRoom(); }"); s.pg.wait_for_timeout(800)
    s.ev("() => loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie.mp4'}, true)"); s.pg.wait_for_timeout(2000)
    s.ev("() => applySubText('WEBVTT\\n\\n00:00:00.000 --> 00:00:30.000\\n[MUSIC PLAYING]\\n\\n00:00:00.000 --> 00:00:30.000\\n(sighs) Hello there', 'x')")
    s.pg.wait_for_timeout(500); print('off:', s.ev("() => document.querySelector('#subBox').innerHTML"))
    s.ev("() => { cfg.subNoHI = true; S.subKey = null; drawSubs(); }"); s.pg.wait_for_timeout(400)
    print('on :', s.ev("() => document.querySelector('#subBox').innerHTML"))
    errs(s); b.close()
