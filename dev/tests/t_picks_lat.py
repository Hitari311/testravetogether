import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, latency=300)
    # both pick different at once
    h.ev("() => loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true)")
    g.ev("() => loadFile({kind:'drive', id:'vidS1E200001', name:'Show.S01E02.mp4'}, true)")
    d.wait(1000); print('picks', h.ev("() => S.pick && [S.pick.by, S.pick.f.id]"), g.ev("() => S.pick && [S.pick.by, S.pick.f.id]"))
    d.wait(7000); print('A H', h.st()['cur'], h.st()['paused'], 'G', g.st()['cur'], g.st()['paused'])
    # both pick the same at once
    h.ev("() => loadFile({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'}, true)")
    g.ev("() => loadFile({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'}, true)")
    d.wait(3000); print('B H', h.st()['cur'], h.st()['paused'], 'G', g.st()['cur'], g.st()['paused'])
    # host picks, guest picks something else 1s later
    h.ev("() => loadFile({kind:'drive', id:'vidS2E100001', name:'Show.S02E01.mp4'}, true)"); d.wait(1000)
    g.ev("() => loadFile({kind:'drive', id:'vidS2E200001', name:'Show.S02E02.mp4'}, true)")
    d.wait(8000); print('C H', h.st()['cur'], h.st()['paused'], 'G', g.st()['cur'], g.st()['paused'])
    errs(h,g); b.close()
