import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# time watched together: counted while playing with the partner connected, shown at the top of History
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(1500); h.ev("() => P.play()"); d.wait(11000)
    x = h.ev("() => togDays()[dayKey()]"); check('playing together counts', x is not None and 8 <= x <= 13, x)
    h.ev("() => userPlayPause()"); d.wait(6000)
    y = h.ev("() => togDays()[dayKey()]"); check('paused does not count', y is not None and abs(y - x) < 5.5, (x, y))
    # history panel: past days give a streak
    h.ev("""() => { const a = togDays(); const d = new Date(); for (let i = 0; i < 4; i++) { a[dayKey(d)] = (a[dayKey(d)] || 0) + 3600; d.setDate(d.getDate() - 1); } store.set('togDays', a);
      stopPlayback && stopPlayback(true); }"""); d.wait(1500)
    h.ev("() => { S.current = null; S.sgView = 'hist'; renderHistory(); }"); d.wait(800)
    t = h.ev("() => (document.querySelector('.tog') || {}).textContent || ''"); print(t)
    check('history shows the time and the streak', 'Time watched with Guesty' in t and 'In a row' in t and '4 days' in t and 'All time' in t, t)
    h.pg.screenshot(path='/tmp/pt/tog.png')
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
