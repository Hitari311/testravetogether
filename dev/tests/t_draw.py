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
    # phone: drawing with a finger (a vertical drag must draw, not change the volume or open the menu)
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    s = Page(b.new_context(has_touch=True, is_mobile=True), 'Solo', 390, 800)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000); s.ev("() => { P.play(); setVolume(70, false); drMode(true); }"); s.pg.wait_for_timeout(300)
    pr = s.ev("() => { const p = picRect(); return [p.left + p.width * 0.3, p.top + p.height * 0.35, p.height]; }")
    cdp = s.pg.context.new_cdp_session(s.pg)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pr[0], 'y': pr[1]}]})
    for i in range(1, 16):
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': pr[0], 'y': pr[1] + pr[2] * 0.4 * i / 15}]}); s.pg.wait_for_timeout(60)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); s.pg.wait_for_timeout(400)
    st = s.ev(ST); v = s.ev("() => store.get('vol').v")
    check('finger drawing makes a stroke, volume untouched, no menu', len(st) == 1 and st[0][1] > 8 and v == 70 and s.ev("() => document.querySelector('#vmenu').hidden"), (st, v))
    errs(s); b.close()
# full screen with the player locked: drawing still works
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500)
    h.pg.click('#fsBtn'); d.wait(800); h.pg.keyboard.press('l'); d.wait(300); h.pg.keyboard.press('d'); d.wait(300)
    pr = h.ev("() => { const p = picRect(); return [p.left + p.width * 0.3, p.top + p.height * 0.4]; }")
    h.pg.mouse.move(pr[0], pr[1]); h.pg.mouse.down()
    for i in range(10): h.pg.mouse.move(pr[0] + i * 10, pr[1] + i * 3); d.wait(20)
    h.pg.mouse.up(); d.wait(300)
    check('full screen + locked: drawing works', len(h.ev(ST)) == 1 and len(g.ev(ST)) == 1, (h.ev(ST), g.ev(ST)))
    check('and the video kept playing', not h.ev("() => P.paused()"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
