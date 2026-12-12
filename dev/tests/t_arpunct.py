import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from h import *
fresh()
with sync_playwright() as p:
    b, s = solo(p)
    for t in ['.مرحبا بك', '?كيف حالك', '- مرحبا', 'مرحبا.', 'Hello.', '...انتظر', '!".اهلا']:
        print(repr(t), '->', repr(s.ev("t => __fixArPunct(t)", t)))
    errs(s); b.close()
