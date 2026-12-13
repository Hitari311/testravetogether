import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    load = "() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"
    h.ev(load); d.wait(2500); print('auto', h.ev("() => S.subName"))
    # pick E2's subtitle by hand for E1
    h.ev("() => { document.querySelector('#ccBtn').click(); }"); d.wait(1200)
    h.ev("() => [...document.querySelectorAll('#subList .item')].find(e => /S01E02/.test(e.textContent)).click()"); d.wait(1000)
    print('picked', h.ev("() => S.subName"), g.ev("() => S.subName"))
    h.ev("() => stopPlayback(true)"); d.wait(800); h.ev(load); d.wait(2500)
    print('reloaded', h.ev("() => S.subName"), g.ev("() => S.subName"))
    h.ev("() => { document.querySelector('#ccBtn').click(); }"); d.wait(800); h.ev("() => document.querySelector('#subOff').click()"); d.wait(800)
    h.ev("() => stopPlayback(true)"); d.wait(800); h.ev(load); d.wait(4500)
    print('after off+reload', h.ev("() => S.subName"), g.ev("() => S.subName"))
    errs(h,g); b.close()
