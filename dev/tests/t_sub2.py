import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# second subtitles (just for you): picked with "＋ 2nd" in the subtitles window, then found by language for the next episodes
H.VID = 'vlong.mp4'
H.TREE['SUBSDIR00002'].append(('EPSUBDIR0002', 'Show.S02E02.WEB-GRP', H.FOLDER))
H.TREE['EPSUBDIR0002'] = [('subS2E2en000', '2_English.srt', 'x'), ('subS2E2ar000', '3_Arabic.srt', 'x')]
H.PARENT.update({c[0]: p for p, kids in H.TREE.items() for c in kids})
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
BOX = "() => ({main: [...document.querySelectorAll('#subBox > .cue')].map(e => e.textContent), second: [...document.querySelectorAll('#subBox .sub2 .cue')].map(e => e.textContent), s2: S.sub2 && S.sub2.id, sub: S.current && S.current.sub})"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S2FOLDER0001',name:'Season 2'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS2E100001'].list[0], true); S.bypassPick=false; }"); d.wait(3000)
    print('H main', h.ev(BOX))
    h.ev("() => $('#ccBtn').click()"); d.wait(1500)
    rows = h.ev("() => [...document.querySelectorAll('#subList .item')].map(i => i.querySelector('.name').textContent + ' | ' + ((i.querySelector('.sub2b') || {}).textContent || '-'))")
    print('picker rows', rows)
    check('picker offers ＋ 2nd on the other files (not the main one)', any('2_English.srt | ＋ 2nd' in r for r in rows) and any('3_Arabic.srt | -' in r for r in rows), rows)
    h.ev("() => [...document.querySelectorAll('#subList .item')].find(i => i.querySelector('.name').textContent === '2_English.srt').querySelector('.sub2b').click()")
    d.wait(1500); h.ev("() => P.play()"); d.wait(2500)
    x = h.ev(BOX); print('H', x)
    check('both lines shown', x['main'] == ['Hello there'] and x['second'] == ['Hello there'] and x['s2'] == 'subS2E1en000', x)
    check('language remembered', h.ev("() => store.get('sub2Lang')") == 'en')
    y = g.ev(BOX); print('G', y)
    check('partner: only the main subtitles', y['main'] == ['Hello there'] and y['second'] == [], y)
    d.wait(4000); x = h.ev(BOX); check('moves on with the main line', x['main'] == ['Second line'] and x['second'] == ['Second line'], x)
    # next episode: its English file is found by itself
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS2E200001'].list[1], true); S.bypassPick=false; }"); d.wait(4000)
    h.ev("() => P.play()"); d.wait(2500)
    x = h.ev(BOX); print('ep2', x)
    check('next episode: Arabic main + English 2nd found by itself', x['sub'] == 'subS2E2ar000' and x['s2'] == 'subS2E2en000' and x['second'] == ['Hello there'], x)
    # main subtitles off: the second go too
    h.ev("() => chooseSub(null, null, true)"); d.wait(800)
    x = h.ev(BOX); check('main off → both gone', x['main'] == [] and x['second'] == [] and x['s2'] is None, x)
    # remove the 2nd language: not picked again
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS2E100001'].list[0], true); S.bypassPick=false; }"); d.wait(3500)
    x = h.ev(BOX); print('back to ep1', x)
    h.ev("() => $('#ccBtn').click()"); d.wait(1500)
    h.ev("() => { const b = [...document.querySelectorAll('#subList .sub2b')].find(b => b.textContent === '✓ 2nd'); b && b.click(); }"); d.wait(800)
    check('removed', h.ev("() => [S.sub2, store.get('sub2Lang')]") == [None, None])
    h.ev("() => closeSubModal()")
    # main subtitles style still works with the HI filter on
    errs(h, g); b.close()
# an untagged English file ("Show.S02E03.srt") is recognised by its text
H.TREE['SUBSDIR00002'].append(('EPSUBDIR0003', 'Show.S02E03.WEB-GRP', H.FOLDER))
H.TREE['EPSUBDIR0003'] = [('subS2E3xx000', 'Show.S02E03.srt', 'x'), ('subS2E3ar000', 'Show.S02E03.ar.srt', 'x')]
H.TREE['S2FOLDER0001'].append(('vidS2E300001', 'Show.S02E03.mp4', 'video/mp4'))
H.PARENT.update({c[0]: p for p, kids in H.TREE.items() for c in kids})
H.SRT = "1\n00:00:01,000 --> 00:00:05,000\nWhat is this? I don't know what you mean.\n\n2\n00:00:06,000 --> 00:00:09,000\nThat is it, and you know it.\n"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { store.set('sub2Lang', 'en'); store.set('subLang', 'ar'); S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S2FOLDER0001',name:'Season 2'}]; renderLib(); }"); d.wait(1500)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS2E300001'].list[S.folderOf['vidS2E300001'].i], true); S.bypassPick=false; }"); d.wait(5000)
    x = h.ev(BOX); print('ep3', x)
    check('untagged English file found as 2nd by its text', x['sub'] == 'subS2E3ar000' and x['s2'] == 'subS2E3xx000', x)
    check('textLang', h.ev("() => [textLang('1\\n00:00:01,000 --> 00:00:02,000\\nWhat is this? I don\\'t know what you mean, and that is it.'), textLang('مرحبا كيف حالك يا صديقي العزيز اليوم'), textLang('12345')]") == ['en', 'ar', None])
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }"); d.wait(1500)
    h.ev("() => { applySubText('WEBVTT\\n\\n00:00:00.500 --> 00:00:30.000\\nmain', 'x'); S.sub2 = { vid: S.current.id, id: 'two', name: 'two', cues: parseVtt('WEBVTT\\n\\n00:00:00.500 --> 00:00:30.000\\nsecond') }; drawSubs(); }"); d.wait(300)
    h.pg.mouse.click(5, 5)
    for k in ('Shift+H', 'Shift+H', 'Shift+H', 'Shift+G'): h.pg.keyboard.press(k); d.wait(100)
    check('Shift+H/G move only the second subtitles', h.ev("() => [S.subOffset, S.sub2Off]") == [0, 0.2], h.ev("() => [S.subOffset, S.sub2Off]"))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
