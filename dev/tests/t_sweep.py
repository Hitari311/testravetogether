import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
SKIP = {'leaveBtn','codeChip'}
def sweep(d, pg, label):
    ids = pg.ev("""() => [...document.querySelectorAll('button, [role=button], .item, summary')].filter(b => b.offsetParent && b.getBoundingClientRect().width > 0).map((b,i) => { b.dataset.sw = i; return [i, b.id || '', (b.textContent||b.title||'').trim().slice(0,24)]; })""")
    for i, bid, txt in ids:
        if bid in SKIP or 'Leave' in txt: continue
        try:
            ok = pg.ev("i => { const b = document.querySelector(`[data-sw=\"${i}\"]`); if (!b || !b.offsetParent) return false; b.click(); return true; }", i)
            d.wait(150)
            pg.pg.keyboard.press('Escape'); d.wait(80)
        except Exception as e:
            print(label, 'click fail', bid, txt, str(e)[:120])
    # overflow check
    ov = pg.ev("() => [...document.querySelectorAll('body *')].filter(e => e.offsetParent && e.getBoundingClientRect().right > innerWidth + 2 && getComputedStyle(e).position !== 'fixed').map(e => (e.id || e.className || e.tagName).toString().slice(0,40) + '<' + (e.parentElement.id || e.parentElement.className) + '> ' + (e.textContent||'').slice(0,30) + ' R' + Math.round(e.getBoundingClientRect().right)).slice(0,10)")
    print(label, 'clicked', len(ids), 'overflowing:', ov)
with sync_playwright() as p:
    for w in (1300, 375):
        b,h,g,d = duo(p, (w, w))
        h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
        d.wait(2500); h.ev("() => P.play()"); d.wait(1000)
        g.ev("() => { const i = document.querySelector('#chatIn, #msgIn, textarea, input[type=text]'); }")
        sweep(d, h, f'H{w}'); sweep(d, g, f'G{w}')
        print(w, 'H', h.st()['cur'], 'G', g.st()['cur'])
        errs(h,g); b.close()
