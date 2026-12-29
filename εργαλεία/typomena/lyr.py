# lyr.py YYMMDD : every odd code inside the lyrics, with the syllables around it (raw codes, before any lyrfix)
import json,sys,collections,re
W='w'+sys.argv[1]; I=json.load(open(W+'/items.json',encoding='utf8')); L=collections.defaultdict(list)
for t in I:
    if t['size']==20.0 and t['font'].startswith('BKLogos'): L[t['page'],round(t['bbox'][1])].append((t['bbox'][0],t['c']))
C=collections.defaultdict(list)
for (p,y),v in L.items():
    v.sort(); s=''.join(c for _,c in v)
    for m in re.finditer(r'[^α-ωΑ-Ω\s\u00b5∆]',s): C[m[0]].append((p,s[max(0,m.start()-9):m.start()]+'['+m[0]+']'+s[m.end():m.end()+7]))
for c,v in C.items(): print(repr(c),len(v),v[:7])
