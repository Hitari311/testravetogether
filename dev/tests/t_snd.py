import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# Volume boost / night mode: the video's sound goes through Web Audio (Drive videos, CORS mode)
H.VID = 'vlong.mp4'
fresh()
LEVEL = """() => new Promise(res => {   // is sound actually coming out of the graph (not silence from a tainted element)?
  const S2 = window.__snd; if (!S2 || !S2.lim) return res(-1);
  const an = S2.ctx.createAnalyser(); an.fftSize = 2048; S2.gain.connect(an);
  setTimeout(() => { const a = new Float32Array(2048); an.getFloatTimeDomainData(a); let m = 0; a.forEach(x => m = Math.max(m, Math.abs(x))); try { S2.gain.disconnect(an); } catch (e) {} res(+m.toFixed(3)); }, 400);
})"""
ST = "() => ({co: video.crossOrigin, hooked: !!(window.__snd && window.__snd.src), ctx: window.__snd && window.__snd.ctx && window.__snd.ctx.state, gain: window.__snd && window.__snd.gain && +window.__snd.gain.gain.value.toFixed(2), chip: document.querySelector('#sndChip').hidden ? '' : document.querySelector('#sndChip').textContent, t: +video.currentTime.toFixed(1), paused: video.paused, failed: window.__snd.failed})"
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    # 1. boost already on: the first video loads in CORS mode and gets hooked up
    b, h, g, d = duo(p)
    h.ev("() => store.set('snd', {boost: 2, night: false})")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(2500)
    s = h.ev(ST); print('H', s)
    check('boost on at load: CORS + hooked', s['co'] == 'anonymous' and s['hooked'] and s['ctx'] == 'running' and s['gain'] == 2, s)
    lv = h.ev(LEVEL); check('sound flows through the graph', lv > 0.05, lv)
    check('chip shows 200%', s['chip'] == '200%', s['chip'])
    gs = g.ev(ST); check('guest untouched (no CORS needed)', gs['co'] is None and not gs['hooked'], gs)
    # night mode on top
    h.ev("() => sndSet({night: true}, true)"); d.wait(500)
    s = h.ev(ST); check('night mode: gain = boost x makeup', abs(s['gain'] - 3.8) < 0.05 and s['chip'] == '🌙200%', s)
    lv = h.ev(LEVEL); check('night: sound flows', lv > 0.05, lv)
    # off again: stays hooked (can't unhook) but gain 1
    h.ev("() => sndSet({night: false, boost: 1}, true)"); d.wait(500)
    s = h.ev(ST); check('off: gain 1, chip hidden', s['gain'] == 1 and s['chip'] == '', s)
    lv = h.ev(LEVEL); check('off: sound still flows', lv > 0.05, lv)
    # next video (still hooked): must load in CORS mode or it would be silent
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1500)
    s = h.ev(ST); check('next video keeps CORS while hooked', s['co'] == 'anonymous' and not s['paused'], s)
    lv = h.ev(LEVEL); check('next video sound flows', lv > 0.05, lv)
    hs, gst = h.st(), g.st(); check('both on the same video in sync', hs['cur'] == gst['cur'] and abs(hs['t'] - gst['t']) < 1.0, (hs['t'], gst['t']))
    errs(h, g); b.close()

    # 2. turned on in the middle of a video: reloads in place at the same spot, partner keeps going
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(1000); h.ev("() => userSeek(40)"); d.wait(3000)
    before = h.ev(ST); check('not hooked before', not before['hooked'] and before['co'] is None, before)
    h.ev("() => sndSet({night: true}, true)"); d.wait(3000)
    s = h.ev(ST); print('after', s)
    check('switched in place', s['co'] == 'anonymous' and s['hooked'] and not s['paused'] and s['t'] > before['t'], s)
    lv = h.ev(LEVEL); check('sound flows after switch', lv > 0.05, lv)
    d.wait(2000)
    hs, gst = h.st(), g.st(); check('still in sync', abs(hs['t'] - gst['t']) < 1.0 and not hs['paused'] and not gst['paused'], (hs, gst))
    # arrow keys: up past 100% goes into the boost, down comes back
    h.pg.mouse.click(5, 5); h.ev("() => store.set('vol', {v: 100, muted: false})")
    for _ in range(2): h.pg.keyboard.press('ArrowUp'); d.wait(150)
    s = h.ev(ST); check('↑↑ at 100% → boost 150%', abs(s['gain'] - 1.5 * 1.9) < 0.05, s)
    for _ in range(3): h.pg.keyboard.press('ArrowDown'); d.wait(150)
    s = h.ev(ST); v = h.ev("() => store.get('vol').v"); check('↓↓↓ → boost off, then volume 95', s['gain'] == 1.9 and v == 95, (s, v))
    errs(h, g); b.close()

    # 3. paused while switching: stays paused on the same frame
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(1000); h.ev("() => userSeek(30)"); d.wait(1500); h.ev("() => userPlayPause()"); d.wait(1500)
    before = h.ev(ST)
    h.ev("() => sndSet({boost: 2}, true)"); d.wait(2500)
    s = h.ev(ST); check('paused switch keeps pause + spot', s['paused'] and abs(s['t'] - before['t']) < 0.3 and s['hooked'], (before, s))
    gst = g.st(); check('partner still paused', gst['paused'], gst)
    errs(h, g); b.close()

    # 4. Drive refuses CORS: nothing breaks, the video keeps playing with normal sound
    b, h, g, d = duo(p)
    def nocors(route):  # Drive refuses the video in CORS mode (the player normally loads it in no-cors mode)
        if 'alt=media' in route.request.url and 'vidMovie' in route.request.url and 'origin' in route.request.headers:
            return route.abort()
        return route.fallback()
    h.pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), nocors)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => P.play()"); d.wait(1500)
    h.ev("() => sndSet({boost: 2}, true)"); d.wait(3000)
    s = h.ev(ST); print('nocors', s)
    check('no CORS: not hooked, still playing, marked failed', not s['hooked'] and not s['paused'] and s['failed'], s)
    errs(h, g); b.close()
    b, h, g, d = duo(p)
    h.pg.route(re.compile(r'https://www\.googleapis\.com/drive/.*'), nocors)
    h.ev("() => store.set('snd', {boost: 2, night: false})")
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(3000); h.ev("() => P.play()"); d.wait(2500)
    s = h.ev(ST); err = h.ev("() => document.querySelector('#errNote').classList.contains('show') && document.querySelector('#errNote').textContent")
    print('nocors at load', s, err)
    check('boost on + no CORS at load: plays normally, no error', s['co'] is None and not s['hooked'] and not s['paused'] and s['t'] > 1 and not err, (s, err))
    errs(h, g); b.close()

    # 5. no tap yet (AudioContext suspended): must NOT hook (it would be silent), hooks on the first tap
    b = p.chromium.launch()  # normal autoplay policy
    hp = Page(b.new_context(), 'Solo', 1300, 800)
    hp.ev("() => store.set('snd', {boost: 2, night: false})")
    # like a real browser before the first tap: the AudioContext stays suspended until a user gesture
    hp.ev("""() => { window.__gest = false; const R = AudioContext.prototype.resume; AudioContext.prototype.resume = function () { return window.__gest ? R.call(this) : Promise.resolve(); };
      const C = window.AudioContext; window.AudioContext = function (...a) { const c = new C(...a); c.suspend(); return c; }; window.AudioContext.prototype = C.prototype;
      document.addEventListener('pointerdown', () => { window.__gest = true; }, true); }""")
    hp.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    hp.pg.wait_for_timeout(2500)
    s = hp.ev(ST); print('no-gesture', s)
    check('suspended context: not hooked yet', not s['hooked'], s)
    hp.pg.mouse.click(640, 300); hp.pg.wait_for_timeout(1500)
    s = hp.ev(ST); print('after tap', s)
    check('after a tap: hooked and running', s['hooked'] and s['ctx'] == 'running', s)
    errs(hp); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(800); h.pg.mouse.click(5, 5)
    h.pg.keyboard.press('n'); d.wait(2500)
    s = h.ev(ST); check('N turns night mode on', s['hooked'] and abs(s['gain'] - 1.9) < 0.05 and not s['paused'], s)
    h.pg.keyboard.press('n'); d.wait(500)
    s = h.ev(ST); check('N again turns it off', s['gain'] == 1, s)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
