import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# Drive answers 403 for a moment after a jump in a video that was playing fine: wait and retry, no "won't share" error
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
ERR = "() => { const e = document.querySelector('#errNote'); return e && e.classList.contains('show') ? e.textContent : ''; }"
with sync_playwright() as p:
    for refusals, expect_ok in ((3, True), (99, False)):
        b, h, g, d = duo(p)
        state = {'block': 0}
        def r403(route):
            u = route.request.url
            if 'alt=media' in u and state['block'] > 0:
                state['block'] -= 1
                return route.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='<html>Sorry</html>')
            return route.fallback()
        h.pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), r403)
        h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
        d.wait(2000); h.ev("() => P.play()"); d.wait(2000)
        state['block'] = refusals
        # what a jump does when Drive refuses: the stream errors out
        h.ev("() => { video.src = mediaUrl(S.current.id) + '&x=1'; video.load(); }")
        d.wait(6000 if expect_ok else 1000)
        if expect_ok:
            d.wait(9000)
            x = h.st(); e = h.ev(ERR)
            check('brief 403s: retried, playing again, no error', not e and not x['paused'] and x['cur'] == 'vidMovie00001', (e, x['t'], x['paused']))
        else:
            d.wait(60000)
            e = h.ev(ERR)
            check('keeps refusing: honest message (sharing is OK)', 'sharing is OK' in e and "won't share" not in e, e)
        errs(h, g); b.close()
# refused from the very start (never played): still retried, and the message doesn't blame the sharing
with sync_playwright() as p:
    for refusals, expect_ok in ((2, True), (99, False)):
        b, h, g, d = duo(p)
        state = {'block': refusals}
        def r403(route):
            if 'alt=media' in route.request.url and state['block'] > 0:
                state['block'] -= 1
                return route.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/html'}, body='<html>Sorry</html>')
            return route.fallback()
        h.pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), r403)
        h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
        d.wait(16000 if expect_ok else 62000)
        e = h.ev(ERR)
        if expect_ok:
            h.ev("() => P.play()"); d.wait(2000)
            check('start refused twice: retried and plays', not e and not h.st()['paused'], (e, h.st()['t']))
        else:
            check('start refused for good: limit message, not sharing', 'not a sharing problem' in e and 'noReason' not in e, e)
        errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
# the download is refused in a way the page can't read (no CORS on Drive's limit page) while Drive's API answers:
# that's Drive refusing, not "can't reach Google Drive"
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*alt=media.*'), lambda route: route.abort())
    x = h.ev("() => probeDrive({ id: 'vidMovie00001' })")
    check('unreadable refusal counts as a Drive limit', x['status'] == 403 and x['reason'] == 'noReason', x)
    check('message', 'not a sharing problem' in h.ev("p => driveErrorText(p)", x))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
