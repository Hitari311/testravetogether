import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b,h,g,d = duo(p)
    # pending pick, then leave
    h.ev("() => loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4'}, true)"); d.wait(500)
    h.ev("() => document.querySelector('#leaveBtn').click()"); d.wait(7000)
    print('after leave with pending pick: current', h.ev("() => S.current && S.current.id"), 'video src', h.ev("() => video.getAttribute('src')"), 'screen room?', h.ev("() => document.body.classList.contains('in-room')"))
    print('pick', h.ev("() => S.pick"), 'queue', h.ev("() => S.queue.length"), 'upNext', h.ev("() => S.upNext"))
    print('G sees', g.st()['cur'], g.st()['msgs'][-2:], 'G pick', g.ev('() => S.pick'), 'bar hidden', g.ev("() => document.querySelector('#pickBar').hidden"))
    errs(h,g); b.close()
