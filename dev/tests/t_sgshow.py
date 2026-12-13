import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
# "What should we watch?": a show with season folders is one suggestion (its first season), and finishing a season
# offers the next season's first episode under "Next episode"
fresh()
SEC = "() => [...document.querySelectorAll('#sgBody > .sg-sec')].map(s => s.querySelector('h3').textContent + ': ' + [...s.querySelectorAll('.sg-title b')].map(x=>x.textContent).join(' | '))"
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.sgAt = 0; renderSuggest(); }"); d.wait(2500)
    x = h.ev(SEC); print(x)
    check('one card for the show (season 1), no season 2 / specials', x == ['Not watched yet in your Drive: A Movie (2020) | Show S01E01'], x)
    # watched S01E01 and S01E02 (recently)
    h.ev("""() => { const st = stats(); [['vidS1E100001','Show.S01E01.mp4',1],['vidS1E200001','Show.S01E02.mp4',2]].forEach(([id,n,k]) => { st.vids['drive:'+id] = {kind:'drive', id, name:n, last: Date.now() - 1000 + k, n: 1}; }); store.set('stats', st); S.sgAt = 0; renderSuggest(); }"""); d.wait(2500)
    x = h.ev(SEC); print(x)
    check('in progress: next episode S01E03, show not repeated below', x == ['Next episode: Show S01E03', 'Not watched yet in your Drive: A Movie (2020)'], x)
    # finished season 1
    h.ev("""() => { const st = stats(); st.vids['drive:vidS1E300001'] = {kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4', last: Date.now(), n: 1}; store.set('stats', st); S.sgAt = 0; renderSuggest(); }"""); d.wait(2500)
    x = h.ev(SEC); print(x)
    check('season 1 done: next episode is S02E01', x == ['Next episode: Show S02E01', 'Not watched yet in your Drive: A Movie (2020)'], x)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
# a folder of films: each film is suggested (not just one per folder)
import h as H
H.TREE['ROOTFOLDER01'].append(('FILMFOLDER01', 'Movies', H.FOLDER))
H.TREE['FILMFOLDER01'] = [('vidFilmA0001', 'Alpha (2001).mp4', 'video/mp4'), ('vidFilmB0001', 'Beta (2002).mp4', 'video/mp4'), ('vidFilmC0001', 'Gamma (2003).mp4', 'video/mp4')]
H.PARENT.update({c[0]: p for p, kids in H.TREE.items() for c in kids})
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.sgAt = 0; renderSuggest(); }"); d.wait(2500)
    x = h.ev(SEC); print(x)
    check('films folder: every film', len(x) == 1 and all(n in x[0] for n in ('Alpha', 'Beta', 'Gamma', 'Show S01E01', 'A Movie')), x)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
