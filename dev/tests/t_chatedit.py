import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
W = "() => [...document.querySelectorAll('#msgs .mrow')].slice(-1).map(r => [r.querySelector('.msg').textContent.slice(0,60), [...r.querySelectorAll('.watch-link')].length, [...r.querySelectorAll('.ts-link')].length])"
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { const i = document.querySelector('#chatIn'); i.value = 'look https://youtu.be/dQw4w9WgXcQ'; sendChat(i); }"); d.wait(800)
    print('sent', h.ev(W), g.ev(W))
    rid = h.ev("() => [...document.querySelectorAll('#msgs .mrow')].pop().dataset.id")
    h.ev("id => { applyEdit(id, 'actually at 12:30 instead'); send({ type: 'medit', id, text: 'actually at 12:30 instead' }); }", rid); d.wait(800)
    print('edited', h.ev(W), g.ev(W))
    h.ev("id => { applyDelete(id); send({ type: 'mdel', id }); }", rid); d.wait(800)
    print('deleted', h.ev(W), g.ev(W))
    errs(h,g); b.close()
