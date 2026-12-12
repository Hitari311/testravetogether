import sys, os, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import h as H
from h import *
fresh()
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
ACTS = {
 'toggle': "() => S.current && userPlayPause()",
 'nearend': "() => S.current && userSeek(Math.max(0, (video.duration || 40) - 2))",
 'skip': "() => (S.current || S.queue.length) && $('#skipBtn').click()",
 'prev': "() => prevEpisode()",
 'upgo': "() => S.upNext && upNextGo(true)",
 'upno': "() => S.upNext && upNextCancel(true)",
 'queue': "() => addToQueue({kind:'drive', id:'vidMovie00001', name:'A Movie (2020).mp4'})",
 'pick': "() => loadFile({kind:'drive', id:'vidS1E200001', name:'Show.S01E02.mp4'}, true)",
}
with sync_playwright() as p:
    b,h,g,d = duo(p, latency=120)
    h.ev("() => { S.path = [{id:'ROOTFOLDER01',name:'Library'},{id:'SHOWFOLDER01',name:'My Show'},{id:'S1FOLDER0001',name:'Season 1'}]; renderLib(); }"); d.wait(1200)
    h.ev("() => { S.bypassPick = true; loadFile(S.folderOf['vidS1E100001'].list[0], true); S.bypassPick=false; }"); d.wait(2500); h.ev("() => P.play()"); d.wait(500)
    bad = 0
    for step in range(40):
        who = random.choice([h, g]); a = random.choice(list(ACTS))
        try: who.ev(ACTS[a])
        except Exception as e: print('act err', a, str(e)[:100])
        d.wait(random.choice([300, 900, 2000]))
        if step % 8 == 7:
            d.wait(13000)
            x, y = h.st(), g.st()
            ok = x['cur'] == y['cur'] and x['paused'] == y['paused'] and abs(x['t'] - y['t']) < 1 and bool(x['upNext']) == bool(y['upNext'])
            bad += not ok
            print(step, 'H', x['cur'], x['t'], x['paused'], x['upNext'], '| G', y['cur'], y['t'], y['paused'], y['upNext'], 'OK' if ok else 'MISMATCH')
    print('mismatches', bad)
    errs(h,g); b.close()
