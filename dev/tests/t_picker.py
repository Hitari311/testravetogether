import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S2FOLDER0001',name:'Season 2'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS2E100001', name:'Show.S02E01.mp4'}, true); S.bypassPick=false; }"); d.wait(3000)
    h.ev("() => document.querySelector('#ccBtn').click()"); d.wait(1000)
    print(h.ev("() => [document.querySelector('#subCrumbs').textContent, [...document.querySelectorAll('#subList .item')].map(e=>e.textContent.trim())]"))
    h.ev("() => [...document.querySelectorAll('#subList .item')].find(e => /English.srt/.test(e.textContent) && !/forced/.test(e.textContent)).click()"); d.wait(1000)
    print(h.ev("() => [store.get('subLang'), S.subName]"), g.ev("() => S.subName"))
    errs(h,g); b.close()
