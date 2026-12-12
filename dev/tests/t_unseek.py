import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
def load(pg, id, name): pg.ev("([i,n]) => { S.bypassPick = true; loadFile({kind:'drive', id:i, name:n}, true); S.bypassPick=false; }", [id, name])
with sync_playwright() as p:
    b,h,g,d = duo(p)
    for who in ('host','guest'):
        load(h,'vidS1E100001','Show.S01E01.mp4'); d.wait(2000); h.ev("() => P.play()"); d.wait(500)
        h.ev("() => userSeek(37)"); d.wait(5000)
        print(who, 'upnext', h.st()['upNext'], g.st()['upNext'])
        pg = h if who=='host' else g
        pg.ev("() => { userSeek(20); }"); d.wait(300); pg.ev("() => { if (P.paused()) userPlayPause(); }"); d.wait(11000)
        print(who, 'after seek back', h.st(), '\n   ', g.st()['cur'], g.st()['t'], g.st()['upNext'])
    errs(h,g); b.close()
