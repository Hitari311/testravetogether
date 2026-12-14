import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
# 📸 share this moment: the frame (with the subtitle line drawn on it) goes to the chat for both, with a tappable time
H.VID = 'vlong.mp4'
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1200)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"); d.wait(2500)
    h.ev("() => P.play()"); d.wait(1500)
    h.ev("() => userPlayPause()"); d.wait(800)
    t = h.ev("() => P.time()")
    sub = h.ev("() => document.querySelector('#subBox').textContent")
    h.pg.mouse.click(5, 5); h.pg.keyboard.press('x'); d.wait(4000)  # X = share this moment
    img = h.ev("() => { const i = [...document.querySelectorAll('#msgs .chat-img')].pop(); return i && [i.naturalWidth, i.naturalHeight, i.src.slice(0, 23)]; }")
    print('host img', img, 'sub', sub)
    check('picture in the host chat', img and img[0] > 100 and img[2] == 'data:image/jpeg;base64,', img)
    gimg = g.ev("() => { const i = [...document.querySelectorAll('#msgs .chat-img')].pop(); return i && [i.naturalWidth, i.naturalHeight]; }")
    check('picture reached the partner', gimg and gimg[0] == img[0], gimg)
    cap = g.ev("() => [...document.querySelectorAll('#msgs .msg')].map(m => m.textContent).filter(x => x.includes('📸')).pop()")
    check('caption with the time', cap and '0:0' in cap and 'Show S01E01' in cap, cap)
    # the subtitle line is drawn on: bottom middle has white text pixels on the grabbed frame
    px = h.ev("""() => new Promise(res => { const i = [...document.querySelectorAll('#msgs .chat-img')].pop(); const c = document.createElement('canvas'); c.width = i.naturalWidth; c.height = i.naturalHeight; const g = c.getContext('2d'); g.drawImage(i, 0, 0);
      const d = g.getImageData(0, Math.round(c.height * 0.85), c.width, Math.round(c.height * 0.12)).data; let w = 0, k = 0; for (let j = 0; j < d.length; j += 4) { if (d[j] > 240 && d[j+1] > 240 && d[j+2] > 240) w++; if (d[j] < 20 && d[j+1] < 20 && d[j+2] < 20) k++; } res([w, k]); })""")
    print('white/black px in subtitle band', px)
    check('subtitle drawn (white text with black outline)', sub and px[0] > 50 and px[1] > 50, px)
    errs(h, g); b.close()
with sync_playwright() as p:
    b, h, g, d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'}, true); S.bypassPick=false; }")
    d.wait(2000); h.ev("() => P.play()"); d.wait(500); h.ev("() => userSeek(60)"); d.wait(1500); h.ev("() => userPlayPause()"); d.wait(500)
    h.ev("() => shareMoment()"); d.wait(4500)
    m = h.ev("() => store.get('moments', []).map(x => [x.id, Math.round(x.t), x.th.slice(0, 15)])")
    check('moment kept', len(m) == 1 and m[0][0] == 'vidMovie00001' and 59 <= m[0][1] <= 62 and m[0][2] == 'data:image/jpeg', m)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true); S.bypassPick=false; }"); d.wait(2500)
    h.ev("() => { stopPlayback(true); }"); d.wait(800)
    h.ev("() => { S.sgView = 'hist'; renderHistory(); }"); d.wait(500)
    n = h.ev("() => document.querySelectorAll('#sgBody .mom-c').length"); check('History shows it', n == 1, n)
    h.ev("() => document.querySelector('#sgBody .mom-c').click()"); d.wait(9000)
    x, y = h.st(), g.st()
    check('tapping it goes back there for both', x['cur'] == 'vidMovie00001' and y['cur'] == 'vidMovie00001' and 58 <= x['t'] <= 70 and abs(x['t'] - y['t']) < 1.5, (x['cur'], x['t'], y['t']))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
