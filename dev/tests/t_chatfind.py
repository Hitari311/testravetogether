import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 🔎 search the chat
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => document.querySelector('[data-tab=chat]').click()")
    for t in ['pizza tonight?', 'ok', 'which pizza place', 'مرحبا يا حبيبتي', 'later']:
        h.pg.fill('#chatIn', t); h.pg.keyboard.press('Enter'); d.wait(150)
    h.ev("() => $('#chatFindBtn').click()"); d.wait(200)
    h.pg.keyboard.type('PIZZA'); d.wait(500)
    x = h.ev("() => [document.querySelectorAll('#msgs .mrow.chit').length, $('#chatFindN').textContent, document.querySelector('#msgs .mrow.chcur .msg').textContent]")
    check('finds both, starts at the newest', x[0] == 2 and x[1] == '2 / 2' and 'which pizza place' in x[2], x)
    h.pg.keyboard.press('Enter'); d.wait(200)
    x = h.ev("() => [$('#chatFindN').textContent, document.querySelector('#msgs .mrow.chcur .msg').textContent]")
    check('Enter goes to the older one', x[0] == '1 / 2' and 'pizza tonight' in x[1], x)
    h.ev("() => { const i = $('#chatFindIn'); i.value = 'مرحبا'; i.dispatchEvent(new Event('input')); }"); d.wait(400)
    check('Arabic', h.ev("() => document.querySelectorAll('#msgs .mrow.chit').length") == 1)
    h.pg.screenshot(path='/tmp/pt/chatfind.png')
    h.pg.keyboard.press('Escape'); d.wait(200)
    check('Esc closes and clears', h.ev("() => [document.querySelector('#chatFind').hidden, document.querySelectorAll('#msgs .mrow.chit').length]") == [True, 0])
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
