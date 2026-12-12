import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(2000)
    cdp = h.pg.context.new_cdp_session(h.pg); cdp.send('Performance.enable')
    m0 = {x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    time.sleep(10)
    m1 = {x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    for k in ('ScriptDuration','TaskDuration','LayoutDuration','RecalcStyleDuration','LayoutCount','RecalcStyleCount'):
        print(k, round(m1[k]-m0[k],3))
    b.close()
