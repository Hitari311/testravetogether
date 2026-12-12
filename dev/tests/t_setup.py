import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    for w in (375, 320):
        b, s = solo(p, w, 740)
        s.ev("() => { fillSetup(); show('setup'); }"); s.pg.wait_for_timeout(500)
        print(w, s.ev("""() => ['fYtMode','mcBg'].map(id => { const e = document.getElementById(id); if (!e) return id+': none'; const r = e.getBoundingClientRect(); const p=e.parentElement; return id + ' ' + e.tagName + ' L' + Math.round(r.left) + ' R' + Math.round(r.right) + ' W' + Math.round(r.width) + ' vis=' + !!e.offsetParent + ' parent=' + (p.id||p.className) + ' pw=' + Math.round(p.getBoundingClientRect().width) + ' ' + getComputedStyle(e).width; })"""))
        s.pg.screenshot(path=f'/tmp/pt/setup{w}.png', full_page=True)
        b.close()
