import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# phones, other players: a tap on YouTube's own player or on a partner's stream reaches the app, not the picture
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and bool(cond)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    s = Page(b.new_context(has_touch=True, is_mobile=True), 'Solo', 390, 800)
    s.ev("() => { S.bypassPick = true; S.current = null; enterRoom(); loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, false); S.bypassPick=false; }")
    s.pg.wait_for_timeout(2000); s.ev("() => P.play()"); s.pg.wait_for_timeout(4200)
    mid = lambda: s.ev("() => document.querySelector('#stage').classList.contains('mid')")
    def tap():
        x, y = s.ev("() => { const r = document.querySelector('#stage').getBoundingClientRect(); return [r.left + r.width * .2, r.top + r.height * .4]; }")
        s.pg.touchscreen.tap(x, y); s.pg.wait_for_timeout(600)
    # the partner's stream picture lies over the player
    s.ev("() => { shareView().hidden = false; }"); tap()
    check('stream picture: a tap shows the buttons, nothing pauses', mid() and not s.ev("() => P.paused()"))
    s.ev("() => { shareView().hidden = true; }"); s.pg.wait_for_timeout(3800)
    # YouTube's own player, faked: an iframe that counts the taps it gets
    s.ev("""() => { const w = document.querySelector('#ytWrap'); w.hidden = false; video.hidden = true;
      window.__fake = { on: true, paused: false }; window.__hits = 0;
      document.querySelector('#yt').innerHTML = '<div style="position:absolute;inset:0" onclick="__hits++"></div>';
      P.embed = () => true; P.ok = () => true; P.paused = () => __fake.paused; P.time = () => 50; P.yt = { getVideoLoadedFraction: () => 1, getDuration: () => 100, getPlayerState: () => 1 }; }""")
    s.pg.wait_for_timeout(700); tap()
    check("YouTube's player: the first tap shows the buttons and isn't a tap on YouTube", mid() and s.ev("() => __hits") == 0)
    tap(); check('with the buttons up YouTube can be tapped (skip ad)', s.ev("() => __hits") == 1)
    s.ev("() => { __fake.paused = true; document.querySelector('#stage').classList.remove('mid'); }"); s.pg.wait_for_timeout(700); tap()
    check("paused: YouTube's own play button works", s.ev("() => __hits") == 2)
    errs(s); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
