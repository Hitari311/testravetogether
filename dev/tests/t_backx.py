import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# phone Back: closes the player menu, stops drawing / pointing first
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, s = solo(p)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(1500)
    s.ev("() => { const r = video.getBoundingClientRect(); video.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 50, clientY: r.top + 50})); }")
    r = s.ev("() => window.__dwBack()"); check('Back closes the menu', r == 'handled' and s.ev("() => document.querySelector('#vmenu').hidden"), r)
    s.ev("() => drMode(true)"); r = s.ev("() => window.__dwBack()"); check('Back stops drawing', r == 'handled' and not s.ev("() => DR.on"), r)
    r = s.ev("() => window.__dwBack()"); check('then Back is the room as before', r == 'room', r)
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
