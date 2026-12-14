import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 📺 episodes list in the player menu; long menus scroll inside small screens
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1200)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"); d.wait(2500)
    h.ev("() => P.play()"); d.wait(500)
    h.pg.mouse.click(400, 300, button='right'); d.wait(300)
    t = h.ev("() => [...document.querySelectorAll('#vmenu button')].map(b => b.textContent).find(x => x.includes('Episodes'))")
    check('menu has Episodes (1 of 3)', t and '1 of 3' in t, t)
    h.ev("() => [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes('Episodes')).click()"); d.wait(300)
    rows = h.ev("() => [...document.querySelectorAll('#vmenu button')].map(b => [b.textContent, b.disabled])")
    check('lists the season, current one marked', len(rows) == 3 and rows[0][0].startswith('▶') and rows[0][1] and 'S01E02' in rows[1][0], rows)
    h.ev("() => [...document.querySelectorAll('#vmenu button')][2].click()"); d.wait(8000)
    x, y = h.st(), g.st()
    check('picking one plays it for both', x['cur'] == 'vidS1E300001' and y['cur'] == 'vidS1E300001', (x['cur'], y['cur']))
    errs(h, g); b.close()
    # a phone held sideways: the long player menu fits and scrolls
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    s = Page(b.new_context(), 'Solo', 740, 360)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000)
    s.ev("() => { const r = video.getBoundingClientRect(); video.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 50, clientY: r.top + 50})); }"); s.pg.wait_for_timeout(300)
    m = s.ev("() => { const m = document.querySelector('#vmenu'), r = m.getBoundingClientRect(); return [r.top, r.bottom, innerHeight, m.scrollHeight > m.clientHeight]; }")
    check('menu inside the screen and scrollable', m[0] >= 0 and m[1] <= m[2] and m[3], m)
    s.ev("() => { document.querySelector('#vmenu').scrollTop = 200; }"); s.pg.wait_for_timeout(300)
    check('scrolling it keeps it open', not s.ev("() => document.querySelector('#vmenu').hidden"))
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
