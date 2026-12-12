import sys; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
from h import *
fresh()
fr = "1\n00:00:01,000 --> 00:00:02,000\nCafé, señor, über naïve garçon\n".encode('cp1252')
ar = "1\n00:00:01,000 --> 00:00:02,000\nمرحبا بك في المنزل يا صديقي العزيز كيف حالك اليوم\n\n2\n00:00:03,000 --> 00:00:04,000\nهذا اختبار للترجمة العربية\n".encode('cp1256')
u8 = "1\n00:00:01,000 --> 00:00:02,000\nCafé مرحبا\n".encode('utf-8')
with sync_playwright() as p:
    b, s = solo(p)
    for name, data in (('fr', fr), ('ar', ar), ('u8', u8)):
        print(name, s.ev("a => decodeSub(new Uint8Array(a).buffer).split('\\n').slice(3).join(' / ')", list(data)))
    b.close()
