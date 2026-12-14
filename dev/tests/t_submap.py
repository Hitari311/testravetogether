import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    cases = [
      ['Show.S01E01.mkv','Show.S01E01.en.srt','Show.S01E01.ar.srt'],
      ['Show.S01E01.mkv','Show.S01E01.English.srt','Show.S01E01.en.forced.srt'],
      ['Show.S01E01.mkv','Show.S01E01.srt','Show.S01E01.en.srt'],
      ['Movie.2020.1080p.mp4','Movie.2020.1080p.eng.srt','Movie.2020.1080p.fre.srt'],
      ['Movie.mp4','Movie.pt-BR.srt'],
      ['Movie (2019).mp4','Movie (2019) [English].srt','Movie (2019) [Arabic].srt'],
      ['Movie 2019.mkv','Movie 2019 - English.srt'],
      ['Up in the Air.mkv','Up in the Air.srt'],
      ['Show.S01E05.1080p.WEB.x264-GRP.mkv','Show.S01E05.srt','Show.S01E06.srt'],
      ['The Office 2x03 HDTV.mkv','The.Office.S02E03.English.srt','The.Office.S02E03.Arabic.srt'],
      ['Show.S01E07.mkv','Other.S01E08.srt'],
    ]
    for c in cases:
        r = s.ev("names => { const files = names.map((n,i) => ({id:'id'+i, name:n, mimeType: /srt$/.test(n)?'text/plain':'video/mp4'})); const m = subMap(files); const v = files[0]; const id = m[baseName(v.name)]; return id ? files.find(f=>f.id===id).name : null; }", c)
        print(c[0], '->', r)
    s.ev("() => store.set('subLang','fr')")
    print('pref fr ->', s.ev("() => { const files=[{id:'a',name:'M.mp4',mimeType:'video/mp4'},{id:'b',name:'M.en.srt',mimeType:''},{id:'c',name:'M.fre.srt',mimeType:''}]; return subMap(files)['m']; }"))
    errs(s); b.close()
# a name with no language next to tagged ones counts as English when ranking ("Show.S01E01.srt" + ".ar.srt")
with sync_playwright() as p:
    b, s = solo(p)
    r = s.ev("""() => { const L = n => n.map(x => ({ id: x, name: x })), r = [];
      store.set('subLang', 'en'); r.push(pickSubFile(L(['Show.S01E01.ar.srt', 'Show.S01E01.srt'])).name);
      store.set('subLang', null); r.push(pickSubFile(L(['Show.S01E01.ar.srt', 'Show.S01E01.srt'])).name);
      store.set('subLang', 'en'); r.push(pickSubFile(L(['Show.S01E01.en.srt', 'Show.S01E01.srt', 'Show.S01E01.ar.srt'])).name);
      return r; }""")
    print('untagged as English:', 'OK' if r == ['Show.S01E01.srt', 'Show.S01E01.ar.srt', 'Show.S01E01.en.srt'] else 'FAIL', r)
    errs(s); b.close()
