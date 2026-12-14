import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# ⟲ What did they say?: back 10 s for both, this video's subtitles on your screen alone for a moment
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
BOX = "() => [...document.querySelectorAll('#subBox .cue')].map(e => e.textContent)"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1200)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"); d.wait(2500)
    h.ev("() => chooseSub(null, null, true)"); d.wait(500)
    h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(12)"); d.wait(2000)
    check('subtitles off', h.ev(BOX) == [] and g.ev(BOX) == [])
    h.pg.mouse.click(5, 5); h.pg.keyboard.press('r'); d.wait(1500)
    x, y = h.st(), g.st()
    check('back ~10 s for both', 3 <= x['t'] <= 6 and 3 <= y['t'] <= 6, (x['t'], y['t']))
    h.ev("() => userSeek(1.5)"); d.wait(1200)
    check('subtitles on my screen only', h.ev(BOX) == ['Hello there'] and g.ev(BOX) == [], (h.ev(BOX), g.ev(BOX)))
    d.wait(5000); check('they follow the video', h.ev(BOX) == ['Second line'], h.ev(BOX))
    h.ev("() => { S.tmpSub.until = Date.now() - 1; }"); d.wait(500)
    check('and go away after a while', h.ev(BOX) == [] and h.ev("() => S.tmpSub") is None, h.ev(BOX))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
