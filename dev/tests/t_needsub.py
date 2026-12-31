import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
# Drive refuses the subtitle file for the partner only: the text comes from the other app
fresh()
ok = True
def check(name, cond, info=''):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name, info)
    ok = ok and cond
with sync_playwright() as p:
    b, h, g, d = duo(p)
    g.pg.route(re.compile(r'https://www\.googleapis\.com/drive/v3/files/sub.*'), lambda r: r.fulfill(status=403, headers={'Access-Control-Allow-Origin': '*'}, body='Sorry'))
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4', sub:'subS1E100001', subName:'matching subtitles'}, true); S.bypassPick=false; }"); d.wait(4500)
    S_ = "() => [S.subName, (S.subCues || []).length]"
    check('partner has the subtitles anyway', g.ev(S_)[1] == 2 and g.ev(S_) == h.ev(S_), (h.ev(S_), g.ev(S_)))
    h.ev("() => chooseSub('subS1E200001', 'Show.S01E02.srt', true)"); d.wait(4000)
    check('also when another file is picked', g.ev(S_) == h.ev(S_) and g.ev(S_)[1] == 2, (h.ev(S_), g.ev(S_)))
    errs(h, g); b.close()
print('ALL PASS' if ok else 'SOME FAILED')
