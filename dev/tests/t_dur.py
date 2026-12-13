import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    print(h.ev("() => [...document.querySelectorAll('#libList .item[data-id] .info')].map(e=>e.textContent)"))
    h.ev("() => decorateLib()"); d.wait(300)
    print(h.ev("() => [...document.querySelectorAll('#libList .item[data-id] .info')].map(e=>e.textContent)"))
    errs(h,g); b.close()
