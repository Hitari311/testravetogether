import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    print(h.pg.title())
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1500)
    print(h.pg.title(), '|', g.pg.title())
    h.ev("() => { Object.defineProperty(document, 'hidden', {get: () => true, configurable: true}); }")
    g.ev("() => sendChat ? (document.querySelector('#chatIn, #msgIn') ? 1 : 0) : 0")
    g.ev("() => send({type:'chat', name:'Guesty', text:'hi', id:'x1'})"); g.ev("() => send({type:'chat', name:'Guesty', text:'yo', id:'x2'})"); d.wait(1500)
    print(h.pg.title())
    errs(h,g); b.close()
