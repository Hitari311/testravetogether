import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E300001'].list[2], true); S.bypassPick=false; }"); d.wait(2500); h.ev("() => P.play()"); d.wait(1000)
    d.wait(4000); g.pg.keyboard.press('Shift+P'); d.wait(1500)
    print('after shift+P at 1s (prev ep)', h.st()['cur'], g.st()['cur'])
    d.wait(3000); h.ev("() => userSeek(20)"); d.wait(1000)
    h.pg.keyboard.press('Shift+P'); d.wait(1500)
    print('after shift+P at 20s (restart)', h.st()['cur'], h.st()['t'], g.st()['t'])
    errs(h,g); b.close()
