import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 😴 still watching? — nobody touched anything for a long while: the next episode waits
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
UN = "() => { const b = document.querySelector('#upNext'); return b && !b.hidden ? b.textContent : ''; }"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1200)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"); d.wait(2500)
    h.ev("() => P.play()"); d.wait(500)
    # 1. someone active: rolls on as usual
    h.ev("() => userSeek(video.duration - 2)"); d.wait(14000)
    x = h.st(); check('active: next episode starts by itself', x['cur'] == 'vidS1E200001', x['cur'])
    # 2. both idle: waits
    for pg_ in (h, g): pg_.ev("() => { S.stillMs = 1000; S.lastAct = Date.now() - 5000; S.peerAct = Date.now() - 5000; }")
    h.ev("() => { video.currentTime = video.duration - 2; }"); d.wait(1500)  # (no user seek: that would count as a touch... it doesn't; it's a script)
    for pg_ in (h, g): pg_.ev("() => { S.lastAct = Date.now() - 5000; S.peerAct = Date.now() - 5000; }")
    d.wait(13000)
    x, y = h.st(), g.st(); a, c = h.ev(UN), g.ev(UN)
    check('idle: still on the old episode, both asked', x['cur'] == 'vidS1E200001' and y['cur'] == 'vidS1E200001' and 'Still watching' in a and 'Still watching' in c, (x['cur'], y['cur'], a, c))
    check('note in chat', '😴' in x['msgs'][-1] and '😴' in y['msgs'][-1], (x['msgs'][-1], y['msgs'][-1]))
    d.wait(4000); check('keeps waiting', h.st()['cur'] == 'vidS1E200001')
    # the partner taps Keep watching
    g.ev("() => [...document.querySelectorAll('#upNext button')].find(b => b.textContent.includes('Keep watching')).click()"); d.wait(3500)
    x, y = h.st(), g.st()
    check('Keep watching from the partner: next episode for both', x['cur'] == 'vidS1E300001' and y['cur'] == 'vidS1E300001' and not x['paused'], (x['cur'], y['cur'], x['paused']))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
