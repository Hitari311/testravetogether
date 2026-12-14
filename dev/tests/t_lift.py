import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 🌗 brighter dark scenes: a filter on the video, from the player menu, remembered on this device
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
    s.ev("() => (t => { const f = () => [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes(t)); if (!f()) { const s = [...document.querySelectorAll('#vmenu button')].find(b => b.textContent.includes('Picture & fun')); if (s) s.click(); } return f(); })('Brighter dark scenes').click()"); s.pg.wait_for_timeout(300)
    f = s.ev("() => getComputedStyle(video).filter"); check('filter on', 'brightness(1.18)' in f, f)
    check('remembered', s.ev("() => store.get('lift')") is True)
    s.ev("() => setLift(false)"); check('off', s.ev("() => getComputedStyle(video).filter") == 'none')
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
