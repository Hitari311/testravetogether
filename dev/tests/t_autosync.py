import sys, os, random, subprocess, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
# 🪄 subtitle timing by listening: a video with "talking" (tone bursts) and subtitles 2 s late → moved 2 s earlier;
# subtitles that don't match the talking → left alone
fresh()
def make():
    random.seed(5); wins, t = [], 1.0
    while t < 115:
        d = random.uniform(0.8, 3.5); wins.append((round(t, 2), round(t + d, 2))); t += d + random.uniform(0.6, 4.0)
    expr = '+'.join(f'between(t,{a},{b})' for a, b in wins)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc=size=320x180:rate=15:duration=120',
      '-f', 'lavfi', '-i', f"aevalsrc='0.5*sin(2*PI*700*t)*sin(2*PI*3*t)*({expr})+0.003*(random(0)-0.5)':s=44100:d=120",
      '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', '/tmp/pt/vspeech.mp4'], check=True)
    return wins
WINS = make()
def srt(wins, shift):
    f = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x % 3600 // 60, int(x % 60), round((x % 1) * 1000) % 1000)
    return ''.join(f'{i + 1}\n{f(a + shift)} --> {f(b + shift)}\nline {i + 1}\n\n' for i, (a, b) in enumerate(wins))
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
H.VID = 'vspeech.mp4'
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000)
    h.ev("t => applySubText(t, 'late.srt')", 'WEBVTT\n\n' + srt(WINS, 2.0).replace(',', '.'))
    h.ev("() => P.play()"); d.wait(500)
    h.ev("() => { window.__as.need = 45; asStart(); }")
    d.wait(52000)
    o = h.ev("() => S.subOffset"); go = g.ev("() => S.subOffset")
    print('log', h.ev("() => (window.__dlog || []).filter ? '' : ''"), o, go)
    check('2 s late subtitles moved 2 s earlier', o is not None and abs(o + 2.0) <= 0.2, o)
    check('for both', go == o, go)
    check('normal sound path when no boost (no limiter)', h.ev("() => !!window.__snd.src") )
    errs(h, g); b.close()
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000)
    random.seed(99); other, t = [], 1.0
    while t < 115:
        dd = random.uniform(0.8, 3.5); other.append((round(t, 2), round(t + dd, 2))); t += dd + random.uniform(0.6, 4.0)
    h.ev("t => applySubText(t, 'other.srt')", 'WEBVTT\n\n' + srt(other, 0).replace(',', '.'))
    h.ev("() => P.play()"); d.wait(500)
    h.ev("() => { window.__as.need = 45; asStart(); }")
    d.wait(52000)
    o = h.ev("() => S.subOffset"); check('wrong subtitles: left alone', o == 0, o)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')

# a harder mix: speech-like noise bursts over background music with loud "explosions" that don't match the lines
def make_hard():
    random.seed(11)
    wins, t = [], 1.0
    while t < 115:
        d = random.uniform(0.8, 3.5); wins.append((round(t, 2), round(t + d, 2))); t += d + random.uniform(0.6, 4.0)
    booms = [(random.uniform(5, 110),) for _ in range(6)]
    gate = '+'.join(f'between(t,{a},{b})' for a, b in wins)
    boom = '+'.join(f'between(t,{x[0]:.2f},{x[0]+1.2:.2f})' for x in booms)
    fc = (f"anoisesrc=d=120:c=white:r=44100:a=0.5,bandpass=f=1000:width_type=h:w=1800,volume='0.9*({gate})*(0.6+0.4*sin(2*PI*4*t))':eval=frame[sp];"
          f"aevalsrc='0.08*(sin(2*PI*110*t)+sin(2*PI*220*t)+0.6*sin(2*PI*330*t)+0.4*sin(2*PI*660*t)+0.3*sin(2*PI*1320*t))':s=44100:d=120[mu];"
          f"anoisesrc=d=120:c=pink:r=44100:a=0.8,volume='({boom})':eval=frame[bo];"
          f"[sp][mu][bo]amix=inputs=3:normalize=0[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc=size=320x180:rate=15:duration=120',
      '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', '/tmp/pt/vhard.mp4'], check=True)
    return wins
    
HARD = make_hard()
H.VID = 'vhard.mp4'
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000)
    h.ev("t => applySubText(t, 'late.srt')", 'WEBVTT\n\n' + srt(HARD, 1.4).replace(',', '.'))
    h.ev("() => P.play()"); d.wait(300)
    h.ev("() => { window.__as.need = 60; asStart(); }")
    d.wait(68000)
    o = h.ev("() => S.subOffset"); check('music + explosions: 1.4 s late → moved back', o is not None and abs(o + 1.4) <= 0.2, o)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
# the second subtitles get their own timing fix (just for you); the main ones stay put
H.VID = 'vspeech.mp4'
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000)
    h.ev("t => applySubText(t, 'right.srt')", 'WEBVTT\n\n' + srt(WINS, 0).replace(',', '.'))
    h.ev("t => { S.sub2 = { vid: S.current.id, id: 'two', name: 'two', cues: parseVtt(t) }; S.subKey = null; drawSubs(); }", 'WEBVTT\n\n' + srt(WINS, -2.5).replace(',', '.'))
    h.ev("() => P.play()"); d.wait(300)
    h.ev("() => { window.__as.need = 45; asStart(true); }")
    d.wait(52000)
    x = h.ev("() => [S.subOffset, S.sub2Off]"); check('2nd subtitles fixed on their own', x[0] == 0 and x[1] is not None and abs(x[1] - 2.5) <= 0.2, x)
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
