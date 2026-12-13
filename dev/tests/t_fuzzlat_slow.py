import sys, random; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
random.seed(7)
with sync_playwright() as p:
    b,h,g,d = duo(p, latency=600)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => userPlayPause()"); d.wait(1000)
    bad = 0
    for step in range(30):
        who = random.choice([h, g]); act = random.choice(['toggle', 'seek', 'seek', 'jump', 'wait'])
        if act == 'toggle': who.ev("() => userPlayPause()")
        elif act == 'seek': who.ev("t => userSeek(t)", random.uniform(0, 140))
        elif act == 'jump': who.ev("() => userSeek(P.time() + 10)")
        d.wait(random.choice([200, 600, 1500]))
        if step % 5 == 4:
            d.wait(5000)
            a, c = h.st(), g.st()
            ok = a['paused'] == c['paused'] and abs(a['t'] - c['t']) < 0.6
            if not ok: bad += 1
            print(f"step {step}: H {a['t']:7} {a['paused']!s:5} | G {c['t']:7} {c['paused']!s:5} {'OK' if ok else 'MISMATCH'}")
    d.wait(9000); a, c = h.st(), g.st(); print('final', a['t'], a['paused'], c['t'], c['paused'])
    print('syncs sent by host in last 9s', sum(1 for x in d.sent[-40:] if x == ('Hosty','sync')))
    print(g.ev("() => [S.welcomed, S.isHost, Date.now() - S.lastLocal, S.localWaiting, seekQuiet(), P.paused(), P.embed()]"))
    print(h.ev("() => [P.ok(), S.localWaiting, !!S.heartbeat]"))
    print('mismatches', bad)
    errs(h,g); b.close()
