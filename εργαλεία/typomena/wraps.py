import sys; sys.path.insert(0,'.'); W='w'+sys.argv[1]; OUT='out'+sys.argv[1]      # ID of the booklet
# lines that Neanes wrapped: rows of lyrics in the render whose text is not a book line end
import json,glob,os,re,sys,pymupdf as f
for b in sorted(glob.glob(OUT+'/*.byzx')):
    n=os.path.basename(b)[:-5]; L=f'{W}/lines/{n}.byzx.json'
    if not os.path.exists(L): continue
    E=json.load(open(b,encoding='utf8'))['staff']['elements']; by={}
    for k,p,y in json.load(open(L)): by.setdefault((p,y),[]).append(E[k])
    want=[(p,y,''.join(e.get('lyrics') or '' for e in v if e['elementType']=='Note')) for (p,y),v in sorted(by.items())]
    d=f.open(f'{W}/r/{n}.pdf'); rows=[]
    for pg in d:
        r={}
        for w in pg.get_text('words'):
            if not re.search('[α-ωά-ώἀ-῿Α-Ω]',w[4]): continue
            r.setdefault(round(w[3]),[]).append(w)
        keys=sorted(r); out=[]
        for k in keys:
            if out and k-out[-1][0]<=2: out[-1][1].extend(r[k])
            else: out.append([k,list(r[k])])
        rows+=[''.join(w[4] for w in sorted(v,key=lambda w:w[0])) for _,v in out]
    z=lambda t:re.sub('[^α-ωΑ-Ω]','',t.replace('ς','σ'))
    R=[z(t) for t in rows]
    for p,y,t in want:
        t=z(t)
        if t and not any(t in q or abs(len(t)-len(q))<9 and sum((__import__('collections').Counter(t)-__import__('collections').Counter(q)).values())<2 for q in R): print(n[:20],p,y,t)
