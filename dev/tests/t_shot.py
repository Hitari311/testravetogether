import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='v11.mp4'
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E200001'].list[1], true); S.bypassPick=false; }"); d.wait(2500); h.ev("() => P.play()"); d.wait(1500)
    h.ev("() => userSeek(300)"); d.wait(2000)
    h.pg.mouse.move(400,300); d.wait(300)
    h.pg.screenshot(path='/tmp/pt/desk.png')
    b.close()
