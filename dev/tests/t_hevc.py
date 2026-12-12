import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
fresh()
with sync_playwright() as p:
    for vid in ('vhevc.mp4',):
        H.VID=vid
        b,h,g,d = duo(p)
        h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidMovie00001', name:'A Movie.mp4'}, true); S.bypassPick=false; }")
        d.wait(2000); h.ev("() => P.play()"); d.wait(11000)
        print(vid, h.ev("() => [video.webkitAudioDecodedByteCount, video.webkitVideoDecodedByteCount, video.videoWidth, video.error && video.error.code, video.currentTime]"), h.st()['msgs'][-1][:80], '| G:', g.st()['msgs'][-1][:90])
        errs(h,g); b.close()
