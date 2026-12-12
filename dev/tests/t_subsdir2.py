import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    # host browses season 2 (knows Subs dir); guest does not; host proposes, guest accepts at once
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S2FOLDER0001',name:'Season 2'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => [...document.querySelectorAll('#libList .item')].find(e=>/S02E01/.test(e.textContent)).click()"); d.wait(800)
    g.ev("() => acceptPick()"); d.wait(6000)
    print('H', h.ev("() => [S.current && S.current.id, S.subName, !!S.subText]"), 'G', g.ev("() => [S.current && S.current.id, S.subName, !!S.subText]"))
    print(h.st()['msgs'][-3:]); print(g.st()['msgs'][-3:])
    errs(h,g); b.close()
