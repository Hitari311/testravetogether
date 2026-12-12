import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    print(s.ev("""() => {
      const files = []; for (let i = 1; i <= 600; i++) { files.push({id:'v'+String(i).padStart(11,'0'), name:`Show.S01E${i}.mkv`, mimeType:'video/x-matroska'}); files.push({id:'s'+String(i).padStart(11,'0'), name:`Show.S01E${i}.en.srt`, mimeType:'text/plain'}); }
      const t0 = performance.now(); const m = subMap(files); const t1 = performance.now();
      rememberFolder(files.filter(f => VIDEO_EXT.test(f.name)), m, 'BIG'); const t2 = performance.now();
      return {subMap_ms: +(t1-t0).toFixed(1), remember_ms: +(t2-t1).toFixed(1), matched: Object.keys(m).length};
    }"""))
    b.close()
