import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# picture previews on the seek bar (Drive videos)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
import io
from PIL import Image
class _Pix:  # the preview canvas is "tainted" (Drive is another site), so look at it through a screenshot
    def __call__(self, page):
        loc = page.pg.locator('#seekTip canvas.st-img')
        if not loc.count(): return None
        im = Image.open(io.BytesIO(loc.screenshot())).convert('RGB')
        px = list(im.getdata()); n = sum(1 for r, g_, b_ in px if r + g_ + b_ > 60)
        return [n, sum(r * 3 + g_ * 7 + b_ for r, g_, b_ in px[::7]) % 100000]
PIXF = _Pix()
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(1500)
    box = h.pg.locator('#seek').bounding_box()
    h.pg.mouse.move(400, 300); d.wait(200)
    h.pg.mouse.move(box['x'] + box['width'] * 0.5, box['y'] + box['height'] / 2); d.wait(2500)
    a = PIXF(h); tip = h.ev("() => document.querySelector('#seekTip').textContent")
    check('preview picture at 50%', a is not None and a[0] > 1000, (a, tip))
    h.pg.mouse.move(box['x'] + box['width'] * 0.9, box['y'] + box['height'] / 2); d.wait(2500)
    c = PIXF(h); check('another picture at 90%', c is not None and c[0] > 1000 and c[1] != a[1], (a, c))
    n0 = h.ev("() => window.__pv.cache.size")
    h.pg.mouse.move(box['x'] + box['width'] * 0.5, box['y'] + box['height'] / 2); d.wait(300)
    a2 = PIXF(h); n1 = h.ev("() => window.__pv.cache.size")
    check('cached: back at 50% at once, nothing new loaded', a2 is not None and abs(a2[0] - a[0]) < 200 and n1 == n0, (a, a2, n0, n1))
    st = h.st(); check('the real video was not moved', not st['paused'] and st['t'] < 10, st['t'])
    x, y = h.st(), g.st(); check('partner unaffected', abs(x['t'] - y['t']) < 1 and not y['paused'], (x['t'], y['t']))
    tipbox = h.pg.locator('#seekTip').bounding_box()
    h.pg.mouse.move(box['x'] + 2, box['y'] + box['height'] / 2); d.wait(1500)
    tipbox = h.pg.locator('#seekTip').bounding_box(); check('tip stays on screen at the left end', tipbox and tipbox['x'] >= 0, tipbox)
    h.pg.screenshot(path='/tmp/pt/seekprev.png')
    # a new video: previews of that one
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }"); d.wait(2000)
    check('let go of the old copy', h.ev("() => window.__pv.v === null"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
