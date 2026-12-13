import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
SEC = "() => [...document.querySelectorAll('#sgBody > *')].map(s => (s.querySelector('h3,.sg-h,.sgh,header')||{}).textContent + ': ' + [...s.querySelectorAll('.sg-t, .sgt, .title, b')].map(x=>x.textContent).slice(0,6).join(' | '))"
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.sgAt = 0; renderSuggest(); }"); d.wait(2500)
    print("before", h.ev(SEC), h.ev("() => [...document.querySelectorAll('.sg-dur')].map(e=>e.textContent).slice(0,4)"))
    h.ev("() => videoMenuItems({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}).find(x => x && x.t === 'Mark as watched').fn()"); d.wait(2500)
    print('after mark', h.ev(SEC))
    h.ev("() => videoMenuItems({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}).find(x => x && x.t === 'Mark as not watched').fn()"); d.wait(2500)
    print('after unmark', h.ev(SEC))
    errs(h,g); b.close()
