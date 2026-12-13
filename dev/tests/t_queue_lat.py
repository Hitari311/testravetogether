import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, latency=300)
    h.ev("() => addToQueue({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'})")
    g.ev("() => addToQueue({kind:'drive', id:'vidS1E200001', name:'Show.S01E02.mp4'})")
    d.wait(1500)
    print('H', h.ev("() => S.queue.map(f=>f.id)"), 'G', g.ev("() => S.queue.map(f=>f.id)"))
    g.ev("() => { S.queue.splice(0,1); syncQueue(); }"); d.wait(3000)
    print('after remove H', h.ev("() => S.queue.map(f=>f.id)"), 'G', g.ev("() => S.queue.map(f=>f.id)"))
    errs(h,g); b.close()
