import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# ✏️ drawing on the picture shows on both screens and fades away
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
ST = "() => { const k = Object.keys(window.__dr.strokes); return k.map(x => [x[0] === 'p' ? 'peer' : 'mine', window.__dr.strokes[x].pts.length, window.__dr.strokes[x].done]); }"
with sync_playwright() as p:
    b, h, g, d = duo(p, (1300, 375))
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.pg.mouse.click(5, 5); h.pg.keyboard.press('d'); d.wait(300)
    check('D starts drawing', h.ev("() => window.__dr.on && !document.querySelector('#drawBar').hidden"))
    pr = h.ev("() => { const p = picRect(); return [p.left, p.top, p.width, p.height]; }")
    h.pg.mouse.move(pr[0] + pr[2] * 0.2, pr[1] + pr[3] * 0.3); h.pg.mouse.down()
    for i in range(1, 21): h.pg.mouse.move(pr[0] + pr[2] * (0.2 + 0.03 * i), pr[1] + pr[3] * (0.3 + 0.01 * i)); d.wait(15)
    h.pg.mouse.up(); d.wait(400)
    a, c = h.ev(ST), g.ev(ST)
    check('my stroke', len(a) == 1 and a[0][0] == 'mine' and a[0][1] >= 15 and a[0][2], a)
    check('partner gets the stroke', len(c) == 1 and c[0][0] == 'peer' and c[0][1] == a[0][1] and c[0][2], c)
    check('drawing did not pause', not h.ev("() => P.paused()") and not g.ev("() => P.paused()"))
    # the partner's canvas has pink pixels where the line is (phone, different shape)
    px = g.ev("""() => { const cv = document.querySelector('#drawCv'), gx = cv.getContext('2d'), d = gx.getImageData(0, 0, cv.width, cv.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i+1] < 140 && d[i+3] > 100) n++; return n; }""")
    check('partner sees it drawn', px > 30, px)
    g.pg.screenshot(path='/tmp/pt/draw_m.png')
    d.wait(4800)
    check('it fades away', h.ev(ST) == [] and g.ev(ST) == [], (h.ev(ST), g.ev(ST)))
    h.pg.keyboard.press('Escape'); d.wait(200)
    check('Esc stops drawing', not h.ev("() => window.__dr.on"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
