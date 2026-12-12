import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import h as H
from h import *
H.VID='vlong.mp4'
fresh()
REWIRE = r"""([role]) => {
  const other = role === 'host' ? 'guest' : 'host';
  const handlers = {data: [], close: [], open: []};
  const conn = { open: true, peer: other, send(d) { if (this.open) window.__out.push(JSON.parse(JSON.stringify(d))); },
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); }, close() { if (!this.open) return; this.open = false; window.__out.push({__close: 1}); handlers.close.forEach(f => f()); } };
  window.__in = list => list.forEach(d => { if (d.__close) { if (conn.open) { conn.open = false; handlers.close.forEach(f => f()); } return; } if (conn.open) handlers.data.forEach(f => f(d)); });
  window.__conn = conn;
  if (role === 'guest') { S.gn = 'abcabcabcabc'; cfg.joinPass = 'pw'; S.welcomed = false; S.denied = false; clearTimeout(S.rejoinT); }
  attachConn(conn);
  if (role === 'host') { cfg.roomPass = 'pw'; welcomeGuest({name: 'Guesty', profile: {}, gn: 'abcabcabcabc'}, 'pw'); }
}"""
with sync_playwright() as p:
    b,h,g,d = duo(p)
    h.ev("() => { S.bypassPick = true; loadFile({kind:'drive', id:'vidS1E100001', name:'Show.S01E01.mp4', sub:'subS1E100001', subName:'matching subtitles'}, true); S.bypassPick=false; }")
    d.wait(2500); h.ev("() => userPlayPause()"); d.wait(1500)
    h.ev("() => setSubOffset(1.5, true)"); d.wait(500)
    print('before', h.st()['t'], g.st()['t'], g.ev("() => S.subOffset"))
    h.ev("() => addToQueue({kind:'drive', id:'vidS1E300001', name:'Show.S01E03.mp4'})"); d.wait(3000)
    g.ev("() => __conn.close()"); d.wait(3000)
    print('dropped: H paused', h.st()['paused'], h.st()['msgs'][-1])
    # guest reloads app (lost state): simulate fresh page
    g.pg.reload(); g.pg.wait_for_timeout(800)
    g.ev(H.WIRE.replace("attachConn(conn);\n  S.welcomed = true; S.hostWelcomed = true;", "S.welcomed = false;"), ['guest', 'T1'])
    g.ev(REWIRE, ['guest']); h.ev(REWIRE, ['host'])
    d.wait(6000)
    a, c = h.st(), g.st()
    print('rejoined H', a['cur'], a['t'], a['paused'], '| G', c['cur'], c['t'], c['paused'], 'sub', g.ev("() => [S.subName, S.subOffset]"))
    print(c['msgs'][-3:])
    print('queue G', g.ev("() => S.queue.map(f => f.id)"))
    errs(h,g); b.close()
