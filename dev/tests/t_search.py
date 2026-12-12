import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p, (1300, 375))
    d.wait(1000)
    for pg in (h, g):
        print(pg.name, 'filter hidden', pg.ev("() => document.querySelector('#libFilter').hidden"))
        pg.pg.fill('#libFilter', 's01e02'); d.wait(1500)
        print(pg.ev("() => [...document.querySelectorAll('#libList .item:not([hidden])')].map(e=>e.textContent.trim())"))
    g.pg.screenshot(path='/tmp/pt/search375.png')
    g.ev("() => [...document.querySelectorAll('.lib-all .item')][0].click()"); d.wait(7000)
    print('H', h.st()['cur'], h.ev('() => S.subName'), 'G', g.st()['cur'], g.ev('() => S.subName'))
    errs(h,g); b.close()
