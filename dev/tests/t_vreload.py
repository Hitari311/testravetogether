import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# after the internet drops, a Drive stream that hangs (or fails) is picked up again at the same spot by itself
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info, flush=True)
    ok = ok and cond
CUT = "() => { quietly(() => { video.src = mediaUrl(S.current.id) + '&cut=' + Date.now(); video.load(); video.play().catch(() => {}); }); S.wantPlay = true; }"
NOTE = "() => ({ slow: !$('#slowNote').hidden, err: $('#errNote').classList.contains('show') ? $('#errNote').textContent : '' })"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    g.ev("() => { S.bypassPick = true; }")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(30)"); d.wait(3000)
    # 1. the stream hangs (no error, nothing arrives), then the network comes back
    hang = lambda r: None
    g.pg.route(re.compile(r'.*vlong\.mp4.*'), hang)
    g.ev(CUT); d.wait(4000)
    g.pg.unroute(re.compile(r'.*vlong\.mp4.*'), hang)
    d.wait(22000)
    x, y = h.st(), g.st()
    check('hung stream: playing again near the partner', not y['paused'] and y['t'] > 30 and abs(x['t'] - y['t']) < 2.5, (x['t'], y['t'], y['paused'], g.ev(NOTE)))
    # 2. the internet is gone (requests fail) for 12 s, then back
    gc = g.pg.context
    gc.set_offline(True); g.ev(CUT); d.wait(12000)
    gc.set_offline(False); g.ev("() => window.dispatchEvent(new Event('online'))"); d.wait(12000)
    x, y = h.st(), g.st()
    n = g.ev(NOTE)
    check('offline then online: playing again in sync, no error left', not y['paused'] and abs(x['t'] - y['t']) < 2.5 and not n['err'] and not n['slow'], (x['t'], y['t'], y['paused'], n))
    # 3. the still-loading note goes once the video is there, and Retry keeps the spot
    g.ev("() => { $('#slowNote').hidden = false; }"); t0 = g.st()['t']
    g.pg.click('#slowRetry')
    d.wait(5000)
    y = g.st()
    check('Retry picks up at the same spot', y['t'] >= t0 - 1 and not y['paused'], (t0, y['t'], y['paused']))
    g.ev("() => { $('#slowNote').hidden = false; video.dispatchEvent(new Event('playing')); }")
    check('note hides once the video plays', not g.ev(NOTE)['slow'])
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
