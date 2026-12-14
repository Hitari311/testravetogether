import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# voice notes in the chat (fake mic)
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
import h
_launch = None
with sync_playwright() as p:
    ch = p.chromium
    orig = ch.launch
    ch.launch = lambda *a, **k: orig(*a, **dict(k, args=list(k.get('args', [])) + ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream']))
    b, h_, g, d = duo(p, (1300, 375))
    for x in (h_, g): x.pg.context.grant_permissions(['microphone'])
    h_.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h_.ev("() => P.play()"); d.wait(500)
    h_.ev("() => $('#vnBtn').click()"); d.wait(2600)
    lbl = h_.ev("() => $('#vnBtn').textContent"); check('recording shows a timer', lbl.startswith('● 0:02') or lbl.startswith('● 0:03'), lbl)
    h_.ev("() => $('#vnBtn').click()"); d.wait(1500)
    mine = h_.ev("() => { const a = [...document.querySelectorAll('#msgs .chat-aud')].pop(); return a && [a.src.slice(0, 5), 99999]; }")
    check('my note in my chat', mine and mine[0] == 'blob:', mine)
    theirs = g.ev("() => { const a = [...document.querySelectorAll('#msgs .chat-aud')].pop(); return a && [a.src.slice(0, 5), a.parentNode.textContent]; }")
    check('partner received it', theirs and theirs[0] == 'blob:' and '🎤 0:0' in theirs[1], theirs)
    dur = g.ev("() => new Promise(res => { const a = [...document.querySelectorAll('#msgs .chat-aud')].pop(); a.muted = true; a.play().then(() => setTimeout(() => res([a.paused, +a.currentTime.toFixed(1)]), 800), e => res(String(e))); })")
    check('partner can play it', isinstance(dur, list) and dur[1] > 0.3, dur)
    x = g.ev("() => [+window.__duck.f.toFixed(2)]"); d.wait(600); x2 = g.ev("() => [+window.__duck.f.toFixed(2), +video.volume.toFixed(2)]")
    check('movie quieter while the note plays', x2[0] < 0.5, (x, x2))
    g.ev("() => document.querySelector('[data-tab=chat], #tab-chat, .tabs [data-p=chat]') && document.querySelector('[data-tab=chat], #tab-chat, .tabs [data-p=chat]').click()"); d.wait(400)
    g.pg.screenshot(path='/tmp/pt/vnote_m.png')
    # cancel
    h_.ev("() => $('#vnBtn').click()"); d.wait(1500); h_.ev("() => $('#vnCancel').click()"); d.wait(800)
    n = g.ev("() => document.querySelectorAll('#msgs .chat-aud').length")
    check('cancelled note is not sent', n == 1 and h_.ev("() => $('#vnBtn').textContent") == '🎤', n)
    errs(h_, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
with sync_playwright() as p:
    b, h_, g, d = duo(p, (1300, 375))
    g.ev("() => document.querySelector('[data-tab=chat]').click()"); d.wait(300)
    vis = lambda: g.ev("() => [getComputedStyle($('#vnBtn')).display !== 'none', getComputedStyle($('#chatSend')).display !== 'none']")
    check('phone, empty: mic instead of send', vis() == [True, False], vis())
    g.ev("() => { $('#chatIn').value = '😊'; }"); d.wait(600)
    check('phone, emoji from the picker: send is back', vis() == [False, True], vis())
    g.pg.fill('#chatIn', 'hi'); g.pg.keyboard.press('Enter'); d.wait(400)
    check('after sending: mic again', vis() == [True, False], vis())
    check('desktop: both', h_.ev("() => [getComputedStyle($('#vnBtn')).display !== 'none', getComputedStyle($('#chatSend')).display !== 'none']") == [True, True])
    g.pg.screenshot(path='/tmp/pt/vnote_bar.png')
    errs(h_, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
