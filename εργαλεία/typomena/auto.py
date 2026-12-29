# auto.go(K, B, cut=[(name,page,y)], skip={'NN':[(p,y)]}, drop=['NN'], ren={'NN':name}) : plan from outs.json; cut = a new file that starts at page,y inside another
import json,re,os,mkplan
def go(K,B={},cut=[],skip={},drop=[],ren={},**kw):
    O=[tuple(o) for o in json.load(open(f'w{K}/outs.json',encoding='utf8'))]
    for n,p,y in cut:
        for i,(m,a,b,c,d) in enumerate(O):
            if (a,b)<(p,y)<(c,d): O[i:i+1]=[(m,a,b,*((p-1,709) if y==0 else (p,y))),(n,p,y,c,d)]; break
        else: raise SystemExit(f'cut {n} fits nowhere')
    for i in range(len(O)-2,-1,-1):      # the same number twice in a row is one file
        if O[i][0][:2]==O[i+1][0][:2]!='--': O[i:i+2]=[(O[i][0],*O[i][1:3],*O[i+1][3:])]
    R=[]
    for n,*r in O:
        k=n[:2]
        if k=='--' or k in drop: continue
        R.append([ren.get(k,n),*r,list(skip.get(k,[]))])
    # black 20pt lines without any neume over them (verses, acrostics) are text
    import pymupdf,textdecode as T
    ff=f'w{K}/textLines.json'; X=json.load(open(ff)) if os.path.exists(ff) else []
    G=json.load(open(f'w{K}/glyphs.json',encoding='utf8')); N={}; Q={}
    for o in json.load(open(f'w{K}/imgs.json')):
        if G.get(o['id'],{}).get('role') in ('A','O','I','P','E','H','K2','HAM','Et'): N.setdefault(o['page'],[]).append(o['y0']+(o['y1']-o['y0'])*.17)
    for t in json.load(open(f'w{K}/items.json',encoding='utf8')):
        if t['size']==20.0 and t['font'].startswith('BKLogos') and t['c'].strip(): Q.setdefault((t['page'],round(t['bbox'][1])),[]).append(t['c'])
    P=sorted({p for (p,y),c in Q.items() if p>12 and len(c)>14 and not any(-45<n-y<8 for n in N.get(p,()))})
    if P:
        d=pymupdf.open(open(f'w{K}/pdfpath.txt',encoding='utf8').read().strip())
        for p in P:
            for l in T.page_lines(d[p-1]):
                if 19<l['size']<21 and not all(q['red'] for q in l['segs']) and not any(-62<n-l['y']<-8 for n in N.get(p,())) and len(''.join(q['text'] for q in l['segs']))>14 and [p,round(l['y'])] not in X: X.append([p,round(l['y'])])
        print('text lines',[(x,'') for x in X])
    if X: json.dump(X,open(ff,'w'))
    # red asterisks over the neumes (Ευλογητάρια) -> red annotation on the note under them
    f=f'w{K}/marks.json'; M=json.load(open(f,encoding='utf8')) if os.path.exists(f) else []
    Y={}
    for t in json.load(open(f'w{K}/items.json',encoding='utf8')):
        if t['size']==20.0 and t['font'].startswith('BKLogos'): Y.setdefault(t['page'],set()).add(round(t['bbox'][1]))
    for l in open(f'w{K}/txt.out',encoding='utf8',errors='replace'):
        m=re.match(r'(\d+) (\d+) (\d+) \d+ text R [Α-Ω]?(\*+)\s*$',l)
        w=re.match(r'(\d+) (\d+) (\d+) \d+ text R (Σ?ΙΓΑ|Σιγά|Δ?ΥΝΑΤΑ|Δυνατά|Μ?ΟΝΩΔΙΑ|Ο ΧΟΡΟΣ|Χωρ[ὶί]ς Ἰσοκράτημα)( ΣΙΓΑ| ΔΥΝΑΤΑ)?\s*$',l)      # red dynamics over the neumes, first letter read as a drop cap
        if w:
            p,y,x=int(w[1]),int(w[2]),int(w[3]); c=[v for v in Y.get(p,()) if y+8<v<y+40]
            if c and [p,y] not in [q[:2] for q in M]:
                M.append([p,y,p,min(c),x,{'ΙΓΑ':'ΣΙΓΑ','ΥΝΑΤΑ':'ΔΥΝΑΤΑ','ΟΝΩΔΙΑ':'ΜΟΝΩΔΙΑ'}.get(w[4],w[4])])
                if w[5]: M.append([p,y,p,min(c),x+64,w[5].strip()])
        if m:
            p,y,x=int(m[1]),int(m[2]),int(m[3]); c=[v for v in Y.get(p,()) if y+8<v<y+40]
            if c and [p,y] not in [q[:2] for q in M]: M.append([p,y,p,min(c),x,m[4]])
    # the asterisks themselves are not lyrics (2015: 20pt)
    I=json.load(open(f'w{K}/items.json',encoding='utf8')); J=[t for t in I if not(t['c']=='*' and t['size']==20.0 and any(q[0]==t['page'] and abs(q[1]-t['bbox'][3])<6 and q[5][0]=='*' for q in M))]
    if len(J)<len(I): json.dump(J,open(f'w{K}/items.json','w',encoding='utf8'),ensure_ascii=False)
    if M: json.dump(M,open(f,'w',encoding='utf8'),ensure_ascii=False)
    for o in R:      # an asterisk placed over its note is not a text line as well
        o[5]+=[q[:2] for q in M if (q[5][0]=='*' or q[5][:2] in('Σι','Δυ','Χω')) and tuple(o[1:3])<=(q[0],q[1])<=tuple(o[3:5])]
        if not o[5]: o.pop()
    mkplan.run(K,B,[tuple(o) for o in R],**kw)
