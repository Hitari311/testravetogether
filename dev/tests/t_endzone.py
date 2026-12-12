import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    print([s.ev("d => endZone(d)", d) for d in (40, 1320, 2700, 7200, 14400)])
    errs(s); b.close()
