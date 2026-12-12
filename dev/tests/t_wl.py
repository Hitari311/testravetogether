import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, (1300, 375))
    g.ev("() => sendChat ? 0 : 0")
    h.ev("() => { const i = document.querySelector('#chatIn') || document.querySelector('#msgIn'); i.value = 'watch this https://drive.google.com/file/d/vidS1E200001/view?usp=sharing and https://youtu.be/dQw4w9WgXcQ'; sendChat(i); }")
    d.wait(1500)
    print('G buttons', g.ev("() => [...document.querySelectorAll('.watch-link')].map(b=>b.textContent)"), 'H', h.ev("() => [...document.querySelectorAll('.watch-link')].map(b=>b.textContent)"))
    g.ev("() => document.querySelectorAll('.tab, [data-tab]').forEach(t => { if (/Chat/.test(t.textContent)) t.click(); })"); d.wait(500); g.pg.screenshot(path='/tmp/pt/wl.png')
    g.ev("() => document.querySelector('.watch-link').click()"); d.wait(8000)
    print('H', h.st()['cur'], 'G', g.st()['cur'], g.st()['msgs'][-1])
    errs(h,g); b.close()
