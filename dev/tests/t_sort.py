import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    L = "() => [document.querySelector('.lib-sort') && document.querySelector('.lib-sort').textContent, [...document.querySelectorAll('#libList .item')].map(e=>e.querySelector('.name').textContent)]"
    print(h.ev(L)); h.ev("() => document.querySelector('.lib-sort').click()"); d.wait(800); print(h.ev(L))
    print(h.ev("() => S.folderOf['vidS1E100001'].list.map(x=>x.name)"))
    h.ev("() => document.querySelector('.lib-sort').click()"); d.wait(800); print(h.ev(L))
    errs(h,g); b.close()
