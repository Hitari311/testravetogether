import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    print(h.ev("() => videoMenuItems({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'}).filter(x => x && x.t).map(x => x.t)"))
    h.ev("() => videoMenuItems({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'}).find(x => x && /earlier|episodes 1/.test(x.t)).fn()"); d.wait(500)
    print(h.ev("() => [...document.querySelectorAll('#libList .item')].map(e => e.textContent.trim().slice(0,14) + (e.classList.contains('done') ? ' ✓' : ''))"))
    print(h.ev("() => videoMenuItems({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'}).filter(x => x && x.t).map(x => x.t).slice(-2)"))
    errs(h,g); b.close()
