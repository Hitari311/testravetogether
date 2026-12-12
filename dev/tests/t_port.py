import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, (1300, 375))
    g.pg.set_viewport_size({'width': 375, 'height': 760})
    g.pg.route(re.compile(r'https://drive\.google\.com/thumbnail.*'), lambda r: r.fulfill(path='/tmp/pt/th.jpg', content_type='image/jpeg'))
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1000)
    h.ev("() => userSeek(630)"); d.wait(2500)
    g.pg.screenshot(path='/tmp/pt/port1.png')
    h.ev("() => userSeek(656)"); d.wait(6000)
    g.pg.screenshot(path='/tmp/pt/port2.png')
    print(g.st()['upNext'])
    errs(h,g); b.close()
