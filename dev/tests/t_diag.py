import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 🩺 Settings → Check this device
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }"); d.wait(1500)
    h.ev("() => $('#roomSettingsBtn').click()"); d.wait(500)
    h.ev("() => $('#diagBtn').click()"); d.wait(2500)
    rows = h.ev("() => [...document.querySelectorAll('#diagList .diag-r')].map(r => r.textContent)")
    print('\n'.join(rows))
    check('report lists the checks', len(rows) >= 12 and any('H.264 video' in r and '✅' in r for r in rows) and any('This video readable (CORS)yes' in r for r in rows), len(rows))
    h.pg.screenshot(path='/tmp/pt/diag.png')
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
