import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
def load(pg, id, name): pg.ev("([i,n]) => { S.bypassPick = true; loadFile({kind:'drive', id:i, name:n}, true); S.bypassPick=false; }", [id, name])
with sync_playwright() as p:
    b,h,g,d = duo(p)
    # 1: queue beats up next
    load(h,'vidS1E100001','Show.S01E01.mp4'); d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.ev("() => addToQueue({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'})"); d.wait(300)
    h.ev("() => userSeek(37)"); d.wait(6000)
    print('1 queue next ->', h.st()['cur'], g.st()['cur'], 'upNext', h.st()['upNext'])
    # 2: guest cancels up next
    load(h,'vidS1E100001','Show.S01E01.mp4'); d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.ev("() => userSeek(37)"); d.wait(5000)
    print('2 upnext shown H/G', h.st()['upNext'], g.st()['upNext'])
    g.ev("() => upNextCancel(true)"); d.wait(1500)
    print('2 after cancel', h.st()['cur'], g.st()['cur'], h.st()['upNext'], g.ev("() => !document.querySelector('#suggest').hidden"))
    # 3: guest presses Play now
    load(h,'vidS1E100001','Show.S01E01.mp4'); d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.ev("() => userSeek(37)"); d.wait(5000)
    g.ev("() => upNextGo(true)"); d.wait(3000)
    print('3 play now', h.st()['cur'], g.st()['cur'], h.st()['paused'], g.st()['paused'])
    # 4: sleep timer at end -> no up next
    load(h,'vidS1E100001','Show.S01E01.mp4'); d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.ev("() => { S.sleep = {end: true}; }"); h.ev("() => userSeek(37)"); d.wait(6000)
    print('4 sleep end', h.st()['cur'], h.st()['upNext'], h.st()['paused'])
    errs(h,g); b.close()
