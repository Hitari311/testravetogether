import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    for vid, nm in (('vidS1E200001','Show.S01E02.mp4'), ('vidS1E300001','Show.S01E03.mp4'), ('vidS2E100001','Show.S02E01.mp4')):
        h.ev("([i, n]) => { S.bypassPick = true; loadFile({kind:'drive', id:i, name:n}, true); S.bypassPick=false; }", [vid, nm]); d.wait(3500)
        print(vid, 'H', h.ev("() => [S.subName, !!S.subText]"), 'G', g.ev("() => [S.subName, !!S.subText]"))
    errs(h,g); b.close()
