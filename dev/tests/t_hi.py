import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    for t in ['[MUSIC PLAYING]', '(laughs) You did it!', '- [gasps]\n- What was that?', '♪ La la la ♪', 'Normal line', '<i>(whispering)</i> Hello']:
        print(repr(t), '->', repr(s.ev("t => __stripHI(t)", t)))
    errs(s); b.close()
