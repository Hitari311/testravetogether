import sys, io, zipfile, json; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# online subtitles (SubDL, faked here) can be added as the second subtitles
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
zb = io.BytesIO()
with zipfile.ZipFile(zb, 'w') as z: z.writestr('movie.en.srt', "1\n00:00:01,000 --> 00:00:09,000\nOnline English line\n")
ZIP = zb.getvalue()
def subdl(route):
    u = route.request.url
    if 'api.subdl.com' in u:
        return route.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json'},
                             body=json.dumps({'status': True, 'subtitles': [{'release_name': 'A.Movie.2020.WEB', 'language': 'EN', 'url': '/subtitle/123.zip'}]}))
    return route.fulfill(status=200, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/zip'}, body=ZIP)
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.pg.route(re.compile(r'https://(api|dl)\.subdl\.com/.*'), subdl)
    h.ev("() => { cfg.subdl = 'testkey1234'; S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(500)
    h.ev("() => applySubText('WEBVTT\\n\\n00:00:00.500 --> 00:00:30.000\\nالسطر العربي', 'ar')"); d.wait(300)
    h.ev("() => $('#ccBtn').click()"); d.wait(500)
    h.ev("() => document.querySelector('#subModal .subtabs [data-st=online]').click()"); d.wait(300)
    h.ev("() => { $('#soTitle').value = 'A Movie'; $('#soGo').click(); }"); d.wait(1500)
    rows = h.ev("() => [...document.querySelectorAll('#soList .item')].map(i => i.textContent)")
    check('result has ＋ 2nd', len(rows) == 1 and '＋ 2nd' in rows[0], rows)
    h.ev("() => document.querySelector('#soList .sub2b').click()"); d.wait(2000)
    x = h.ev("() => [[...document.querySelectorAll('#subBox > .cue')].map(e => e.textContent), [...document.querySelectorAll('#subBox .sub2 .cue')].map(e => e.textContent), store.get('sub2Lang')]")
    check('online file shown as second subtitles', x[0] == ['السطر العربي'] and x[1] == ['Online English line'] and x[2] == 'en', x)
    check('main subtitles unchanged for the partner', g.ev("() => document.querySelectorAll('#subBox .sub2').length") == 0)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
# downloading online subtitles as the main ones gives the timing hint; four quick nudges give the tip once
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.pg.route(re.compile(r'https://(api|dl)\.subdl\.com/.*'), subdl)
    h.ev("() => { cfg.subdl = 'testkey1234'; S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500)
    h.ev("() => $('#ccBtn').click()"); d.wait(400)
    h.ev("() => document.querySelector('#subModal .subtabs [data-st=online]').click()"); d.wait(300)
    h.ev("() => { $('#soTitle').value = 'A Movie'; $('#soGo').click(); }"); d.wait(1500)
    h.ev("() => document.querySelector('#soList .item').click()"); d.wait(2000)
    m = h.st()['msgs']; check('hint after online subtitles', any('Fix timing by listening' in x for x in m), m[-2:])
    for i in range(4): h.ev("() => setSubOffset(S.subOffset + 0.1, true)"); d.wait(100)
    check('tip once after nudges', h.ev("() => store.get('asHint', 0)") == 1)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
