import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# The host's Google sign-in runs out in the middle of a film: the partner's video must carry on signed in, never on the
# anonymous link (the one Drive limits). Also: the host is told when the sign-in has ended for good.
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
RELAY = """() => { const plain = mediaUrl; window.__plain = 0;
  mediaUrl = id => { if (S.authToken && !(S.noRelay && S.noRelay.has(id))) return location.origin + '/__dwdrive?id=' + id + '&t=' + S.authToken; window.__plain++; return plain(id); }; }"""
with sync_playwright() as p:
    b, h, g, d = duo(p)
    valid = {'tok1'}; asked = []
    def relay(route):
        t = parse_qs(urlparse(route.request.url).query)['t'][0]; asked.append(t)
        if t not in valid: return route.fulfill(status=401, body='{"error":{"code":401,"status":"UNAUTHENTICATED"}}', content_type='application/json')
        return route.fulfill(status=302, headers={'Location': BASE + 'vlong.mp4'})
    g.pg.route(re.compile(r'.*/__dwdrive.*'), relay)
    g.ev(RELAY)
    h.ev("() => { window.__tok = 'tok1'; window.DWDesktop = { getToken: async () => window.__tok ? { token: window.__tok, exp: Date.now() + 3600e3 } : null }; return refreshAuth(); }")
    d.wait(500)
    check('partner has the sign-in', g.ev("() => S.authToken") == 'tok1')
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => userPlayPause()"); d.wait(1500); h.ev("() => userSeek(40)"); d.wait(2500)
    check('partner plays through the relay', g.ev("() => /__dwdrive/.test(video.src) && !video.paused && S.relayWorked"))
    # an hour later: tok1 is dead, the host's app gets tok2 only when asked
    valid.clear(); valid.add('tok2'); h.ev("() => { window.__tok = 'tok2'; }")
    g.ev("() => { video.src = location.origin + '/__dwdrive?id=' + S.current.id + '&t=tok1&x=1'; video.load(); }")
    d.wait(9000)
    x, y = h.st(), g.st()
    check('carries on signed in with the new token, same spot', g.ev("() => /__dwdrive/.test(video.src) && /tok2/.test(video.src)") and not y['paused'] and abs(x['t'] - y['t']) < 1.5, (x['t'], y['t'], y['paused'], asked[-3:]))
    check('never used the anonymous link', g.ev("() => window.__plain") == 0 and not g.ev("() => !!(S.noRelay && S.noRelay.size)"))
    # Google ends the sign-in for good
    h.ev("() => { window.__tok = null; cfg.oauthId = 'x'; cfg.oauthSecret = 'y'; S.authExp = Date.now() - 1; return refreshAuth(); }"); d.wait(500)
    check('a single failed renewal says nothing yet', not any('sign-in has ended' in m for m in h.st()['msgs']))
    h.ev("async () => { for (let i = 0; i < 4; i++) await refreshAuth(); }"); d.wait(300)
    check('host is told the sign-in ended', any('sign-in has ended' in m for m in h.st()['msgs']), h.st()['msgs'][-1])
    h.ev("() => refreshAuth()"); d.wait(300)
    check('told once', h.ev("() => [...document.querySelectorAll('#msgs *')].filter(e => !e.children.length && /sign-in has ended/.test(e.textContent)).length") == 1)
    # a token that can't be renewed right now (offline) but still works is kept
    h.ev("() => { setAuthToken('tok3', Date.now() + 20 * 60e3); return refreshAuth(); }")
    check('a working token is kept when renewing fails', h.ev("() => S.authToken") == 'tok3')
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
