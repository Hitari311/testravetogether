import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { const i = document.querySelector('#chatIn'); i.value = 'new season: https://drive.google.com/drive/folders/S2FOLDER0001?usp=sharing'; sendChat(i); }"); d.wait(1000)
    print(g.ev("() => [...document.querySelectorAll('.watch-link')].map(b=>b.textContent)"))
    g.ev("() => document.querySelector('.watch-link').click()"); d.wait(1500)
    print(g.ev("() => [document.querySelector('#crumbs').textContent, [...document.querySelectorAll('#libList .item')].map(e=>e.textContent.trim().slice(0,20))]"))
    errs(h,g); b.close()
