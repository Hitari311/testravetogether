import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    cdp = g.pg.context.new_cdp_session(g.pg); cdp.send('Network.enable')
    cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 50, 'downloadThroughput': 10000, 'uploadThroughput': 100000})
    g.ev("() => { window.__ev=[]; ['waiting','stalled','playing','seeking','seeked','pause','play'].forEach(e => video.addEventListener(e, () => __ev.push(e+'@'+video.currentTime.toFixed(1)+' sq='+seekQuiet()+' rs='+video.readyState))); }")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie.mp4'}, true); S.bypassPick=false; }")
    d.wait(1500); h.ev("() => userPlayPause()")
    for i in range(14):
        d.wait(2000); a,b2=h.st(),g.st()
        print(f"{i*2:3}s H t={a['t']:6} p={a['paused']!s:5} buf={a['buf']!s:5} | G t={b2['t']:6} p={b2['paused']!s:5} buf={b2['buf']!s:5} note={g.ev('()=>document.querySelector(\"#bufferNote\").classList.contains(\"show\")')}")
    cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 0, 'downloadThroughput': -1, 'uploadThroughput': -1})
    d.wait(6000); a,b2=h.st(),g.st(); print('after restore', a['t'], a['paused'], b2['t'], b2['paused'])
    print(g.ev('()=>__ev'))
    errs(h,g); b.close()
