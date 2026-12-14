import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# why the pause: quick reasons after pausing, shown on both screens while paused
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
NOTE = "() => { const n = document.querySelector('#brbNote'); return n && !n.hidden ? n.textContent : ''; }"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(1000)
    h.ev("() => userPlayPause()"); d.wait(500)
    check('reasons pop up after pausing', h.ev("() => !document.querySelector('#brbAsk').hidden"))
    h.ev("() => [...document.querySelectorAll('#brbAsk button')][0].click()"); d.wait(2500)
    a, c = h.ev(NOTE), g.ev(NOTE)
    check('both see it with the time', a.startswith('☕ You: Snack break · 0:0') and c.startswith('☕ Hosty: Snack break · 0:0'), (a, c))
    last = g.ev("() => [...document.querySelectorAll('#msgs .mrow')].pop().textContent"); check('in the chat', '☕ Snack break' in last, last)
    g.ev("() => userPlayPause()"); d.wait(1500)
    check('playing clears it', h.ev(NOTE) == '' and g.ev(NOTE) == '', (h.ev(NOTE), g.ev(NOTE)))
    h.ev("() => userPlayPause()"); d.wait(6000)
    check('reasons go away by themselves', h.ev("() => document.querySelector('#brbAsk').hidden"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
