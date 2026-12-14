import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# ⭐ rating a film at its end, shared with the partner and shown in History
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    for x in (h, g): x.ev("() => { S.rateMinDur = 60; }")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(141)"); d.wait(3000)
    cards = [x.ev("() => [...document.querySelectorAll('#msgs .rate-card')].map(c => c.textContent)") for x in (h, g)]
    check('both get the card at the end', all(len(c) == 1 and 'How was “A Movie (2020)”' in c[0] for c in cards), cards)
    h.ev("() => document.querySelectorAll('#msgs .rate-card .stars button')[3].click()"); d.wait(800)
    gm = g.st()['msgs'][-1]; check('partner told', '⭐ Hosty gave “A Movie (2020)” ★★★★☆' in gm, gm)
    g.ev("() => document.querySelectorAll('#msgs .rate-card .stars button')[4].click()"); d.wait(800)
    hm = h.st()['msgs'][-1]; check('host told, with both', 'Guesty gave' in hm and '(you: ★★★★☆)' in hm, hm)
    g.ev("() => document.querySelector('[data-tab=chat]').click()"); d.wait(300); g.pg.screenshot(path='/tmp/pt/rate.png')
    gn = g.ev("() => document.querySelector('#msgs .rate-card small').textContent"); check('card shows both', gn == 'You: ★★★★★ · Hosty: ★★★★☆', gn)
    h.ev("() => { stopPlayback(true); }"); d.wait(1000)
    h.ev("() => { S.sgView = 'hist'; renderHistory(); }"); d.wait(500)
    t = h.ev("() => (document.querySelector('#sgBody .hb.rate') || {}).textContent"); check('History shows the stars', t == 'You ★★★★ · Guesty ★★★★★', t)
    fv = h.ev("() => [...document.querySelectorAll('#sgBody .fav .fav-r')].map(x => x.textContent)"); check('favourites list', fv == ['A Movie (2020)you ★★★★ · Guesty ★★★★★'], fv)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'}]; renderLib(); }"); d.wait(1500)
    lr = h.ev("() => (document.querySelector('#libList .item[data-id=vidMovie00001] .lib-rate') || {}).textContent")
    check('library shows the ratings', lr and '★4 · ★5' in lr, lr)
    # an episode doesn't ask
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(141)"); d.wait(2500)
    n = h.ev("() => document.querySelectorAll('#msgs .rate-card').length"); check('episodes are not rated', n == 1, n)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
