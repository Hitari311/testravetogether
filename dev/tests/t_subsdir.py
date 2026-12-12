import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    # browse to season 1
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    print('S1 items', h.ev("() => [...document.querySelectorAll('#libList .item')].map(e=>e.textContent.trim())"))
    h.ev("() => [...document.querySelectorAll('#libList .item')].find(e=>/E03/.test(e.textContent)).click()"); d.wait(7500)
    print('E03 subs H', h.ev("() => [S.subName, !!S.subText, S.current.sub]"), 'G', g.ev("() => [S.subName, !!S.subText]"))
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S2FOLDER0001',name:'Season 2'}]; renderLib(); }"); d.wait(1500)
    print('S2 items', h.ev("() => [...document.querySelectorAll('#libList .item')].map(e=>e.textContent.trim())"))
    h.ev("() => [...document.querySelectorAll('#libList .item')].find(e=>/S02E01/.test(e.textContent)).click()"); d.wait(8000)
    print('S2E1 subs H', h.ev("() => [S.subName, !!S.subText]"), 'G', g.ev("() => [S.subName, !!S.subText]"))
    print(h.st()['msgs'][-2:])
    errs(h,g); b.close()
