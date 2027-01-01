import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
# ↻ in the library and the subtitles window: new uploads show at once
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and bool(cond)
with sync_playwright() as p:
    b, h, g, d = duo(p)
    names = lambda q='#libList': h.ev("q => [...document.querySelectorAll(q + ' .item .name')].map(e => e.title || e.textContent)", q)
    toast = lambda: h.ev("() => document.querySelector('#toast').textContent")
    go = lambda path: (h.ev("p => { S.path = p; renderLib(); }", path), d.wait(1000))
    press = lambda box='#crumbs': (h.ev("q => document.querySelector(q + ' .lib-ref').click()", box), d.wait(1000))
    ROOT = {'id': 'ROOTFOLDER01', 'name': 'Library'}; S1 = [ROOT, {'id': 'SHOWFOLDER01', 'name': 'My Show'}, {'id': 'S1FOLDER0001', 'name': 'Season 1'}]
    go(S1); n0 = names()
    h.pg.screenshot(path='/tmp/pt/refresh.png')
    check('one button, not spinning', h.ev("() => document.querySelectorAll('#crumbs .lib-ref').length") == 1 and not h.ev("() => document.querySelector('.lib-ref.busy')"))
    press(); check('nothing new', 'Nothing new' in toast() and names() == n0, toast())
    H.TREE['S1FOLDER0001'].append(('vidS1E400001', 'Show.S01E04.mp4', 'video/mp4'))
    go(S1); check('(just reopening within 20 s still shows the old list)', names() == n0)
    h.ev("() => { document.querySelector('#libFilter').value = 'e04'; }")
    press(); check('refresh shows the new episode, search text kept', any('S01E04' in x for x in names()) and '1 new' in toast() and h.ev("() => document.querySelector('#libFilter').value") == 'e04', toast())
    h.ev("() => { document.querySelector('#libFilter').value = ''; applyLibFilter(); }")
    check('Up next knows it too', 'vidS1E400001' in h.ev("() => S.folderOf['vidS1E300001'].list.map(x => x.id)"))
    H.TREE['S1FOLDER0001'].pop(); press(); check('a deleted one goes', names() == n0 and '1 removed' in toast(), toast())
    H.TREE['EMPTYFOLD001'] = []
    go([ROOT, {'id': 'EMPTYFOLD001', 'name': 'New'}]); check('button in an empty folder', h.ev("() => !!document.querySelector('#crumbs .lib-ref')"))
    H.TREE['EMPTYFOLD001'].append(('vidNEW100001', 'New Film.mp4', 'video/mp4')); press(); check('first upload appears', len(names()) == 1, toast())
    h.ev("() => { window.__f = window.fetch; window.fetch = () => Promise.reject(new Error('offline')); }"); press()
    check('no connection: says so, button stays', "Couldn't reach" in toast() and h.ev("() => !!document.querySelector('#crumbs .lib-ref:not(.busy)')"), toast())
    h.ev("() => { window.fetch = window.__f; }"); press(); check('works again', len(names()) == 1 and 'loaded' in toast(), toast())
    # search looks through the whole library: a refresh makes it look again there too
    go([ROOT]); find = lambda: (h.ev("() => { const f = document.querySelector('#libFilter'); f.value = 's02e09'; f.dispatchEvent(new Event('input')); }"), d.wait(1500), h.ev("() => [...document.querySelectorAll('.lib-all .name')].map(e => e.textContent)"))[2]
    find(); H.TREE['S2FOLDER0001'].append(('vidS2E900001', 'Show.S02E09.mp4', 'video/mp4')); a = find(); press(); d.wait(1200)
    c = h.ev("() => [...document.querySelectorAll('.lib-all .name')].map(e => e.textContent)"); check('search finds a new upload in another folder after refresh', not a and len(c) == 1, (a, c))
    # twice in a row quickly, and leaving while it loads
    go(S1); h.ev("() => { const c = () => document.querySelector('#crumbs .lib-ref').click(); c(); c(); S.path = S.path.slice(0, 2); renderLib(); }"); d.wait(1200)
    check('leaving while it refreshes', len(names()) == 3 and h.ev("() => document.querySelectorAll('#crumbs .lib-ref:not(.busy)').length") == 1, names())
    # subtitles window
    h.ev("() => loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true)"); d.wait(1500)
    h.ev("p => { S.subPath = p; document.querySelector('#subModal').hidden = false; renderSubs(); }", S1); d.wait(1000); k = len(names('#subList'))
    H.TREE['S1FOLDER0001'].append(('subNEW000001', 'Show.S01E01.ar.srt', 'x')); press('#subCrumbs')
    check('subtitles window: new file shows', len(names('#subList')) == k + 1, toast())
    h.pg.screenshot(path='/tmp/pt/refresh2.png')
    h.ev("() => { document.querySelector('#subModal').hidden = true; }"); h.pg.set_viewport_size({'width': 390, 'height': 800}); go(S1); h.pg.screenshot(path='/tmp/pt/refresh3.png')
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
