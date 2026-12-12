import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    g.ev("() => { cfg.autoIntro = true; }"); h.ev("() => { cfg.autoIntro = false; }"); [h,g][1].ev("() => { const all = store.get('intro', {}); all['vidS1E100001'] = {from: 10, to: 70, at: Date.now()}; store.set('intro', all); }")
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E200001'].list[1], true); S.bypassPick=false; }"); d.wait(2500); h.ev("() => userPlayPause()"); d.wait(1000)
    h.ev("() => userSeek(8)"); d.wait(8000)
    print('H', h.st()['t'], 'G', g.st()['t'], h.st()['msgs'][-1])
    errs(h,g); b.close()
