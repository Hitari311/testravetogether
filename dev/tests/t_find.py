import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# subtitles → Find: search a line and jump there for both
H.VID = 'vlong.mp4'
H.SRT = "1\n00:00:01,000 --> 00:00:05,000\nHello there\n\n2\n00:00:06,000 --> 00:00:09,000\nSecond line\n\n3\n00:01:10,000 --> 00:01:13,000\nWhere is the <i>treasure</i>?\n\n4\n00:01:40,000 --> 00:01:43,000\nأين الكنزُ؟\n"
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p, (1300, 375))
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1200)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"); d.wait(2500)
    h.ev("() => P.play()"); d.wait(1500)
    g.ev("() => $('#ccBtn').click()"); d.wait(800)
    g.ev("() => document.querySelector('#subModal .subtabs [data-st=find]').click()"); d.wait(300)
    g.pg.keyboard.type('TREASURE'); d.wait(500)
    hits = g.ev("() => [...document.querySelectorAll('#subFindList .find-hit')].map(e => e.textContent)")
    check('finds the line (case, tags ignored)', hits == ['1:10Where is the treasure?'], hits)
    g.pg.screenshot(path='/tmp/pt/find_m.png')
    g.ev("() => { const i = document.querySelector('#subFindIn'); i.value = 'اين الكنز'; i.dispatchEvent(new Event('input')); }"); d.wait(400)
    hits = g.ev("() => [...document.querySelectorAll('#subFindList .find-hit')].map(e => e.textContent)")
    check('Arabic without hamza/harakat matches', len(hits) == 1 and hits[0].startswith('1:40'), hits)
    g.ev("() => document.querySelector('#subFindList .find-hit').click()"); d.wait(3000)
    x, y = h.st(), g.st()
    check('jumped there for both', 100 < x['t'] < 104 and 100 < y['t'] < 104 and not x['paused'], (x['t'], y['t']))
    check('window closed', g.ev("() => document.querySelector('#subModal').hidden"))
    g.ev("() => $('#ccBtn').click()"); d.wait(500)
    vis = g.ev("() => [document.querySelector('#subDrivePane').hidden, document.querySelector('#subFindPane').hidden]")
    check('reopens on the Drive tab', vis == [False, True], vis)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
