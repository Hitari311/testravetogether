import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 👆 point at something: the ring lands on the same spot of the picture on both screens (different shapes)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
REL = "() => { const r = document.querySelector('.ptr'); if (!r) return null; const b = r.getBoundingClientRect(), p = picRect(); return [+(((b.left + b.width / 2) - p.left) / p.width).toFixed(2), +(((b.top + b.height / 2) - p.top) / p.height).toFixed(2), r.textContent]; }"
with sync_playwright() as p:
    b, h, g, d = duo(p, (1300, 375))
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(800)
    pr = h.ev("() => { const p = picRect(); return [p.left + p.width * 0.25, p.top + p.height * 0.7]; }")
    h.pg.keyboard.down('Control'); h.pg.mouse.click(pr[0], pr[1]); h.pg.keyboard.up('Control'); d.wait(500)
    a, c = h.ev(REL), g.ev(REL)
    check('host sees its ring at the spot', a and abs(a[0] - 0.25) < 0.02 and abs(a[1] - 0.7) < 0.02 and a[2] == 'You', a)
    check('partner (phone) sees it at the same spot of the picture', c and abs(c[0] - 0.25) < 0.02 and abs(c[1] - 0.7) < 0.02 and c[2] == 'Hosty', c)
    check('Ctrl+click did not pause', not h.ev("() => P.paused()") and not g.ev("() => P.paused()"))
    g.pg.screenshot(path='/tmp/pt/point_m.png')
    d.wait(3000)
    check('rings go away', h.ev("() => document.querySelectorAll('.ptr').length") == 0)
    # phone: menu → point → tap
    g.ev("() => { const r = video.getBoundingClientRect(); video.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true, clientX: r.left + 50, clientY: r.top + 50})); }"); d.wait(300)
    g.ev("() => (t => { const f = () => [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes(t)); if (!f()) { const s = [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes('Picture & fun')); if (s) s.click(); } return f(); })('Point at something').click()"); d.wait(300)
    q = g.ev("() => { const p = picRect(); return [p.left + p.width * 0.8, p.top + p.height * 0.2]; }")
    g.pg.mouse.click(q[0], q[1]); d.wait(500)
    a = h.ev(REL); check('pointing from the menu', a and abs(a[0] - 0.8) < 0.02 and abs(a[1] - 0.2) < 0.02 and a[2] == 'Guesty', a)
    check('that tap did not pause', not g.ev("() => P.paused()"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
