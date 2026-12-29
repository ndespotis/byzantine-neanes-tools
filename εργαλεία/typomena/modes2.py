# modes2.py YYMMDD : headings of a booklet and their template, as wID/modes.py, but the headings of finished booklets are kept in heads_cache.json
import sys,json,os,glob,pymupdf as fitz,textdecode as T
from multiprocessing import Pool
def heads(a):
    pdf,lo,hi=a; d=fitz.open(pdf); out=[]
    for pn in range(lo,min(hi,d.page_count)+1):
        for l in T.page_lines(d[pn-1]):
            t=''.join(s['text'] for s in l['segs']).strip()
            if t.startswith('Ἦχος') and len(t.rstrip(' ()'))<=10 and l['size']==24: out.append((pn,l['x0'],l['y'],t))
    return out
def sig(imgs,G,pn,y): return sorted(G.get(o['id'],{'n':'?'+o['id'][:6]})['n'] for o in imgs if o['page']==pn and y-45<o['y0']+(o['y1']-o['y0'])*.17<y+12)
FIX={('g90',):300,('g46','g60'):203,('g39','g75'):103,('g50','g90'):3001,('g88',):5010,('g39','g40'):401,('g39','g60'):200}     # signs that older booklets wrote with several templates
if __name__=='__main__':
    K=sys.argv[1]; G=json.load(open('glyphs.json',encoding='utf8')); cf='heads_cache.json'; C=json.load(open(cf,encoding='utf8')) if os.path.exists(cf) else {}
    W=[os.path.dirname(p) for p in sorted(glob.glob('w[0-9]*/plan.json')) if p[1:].split(os.sep)[0]!=K]
    with Pool(4) as p:
        for w in W:
            if w in C: continue
            P=json.load(open(w+'/plan.json',encoding='utf8')); n=fitz.open(P['pdf']).page_count; I=json.load(open(w+'/imgs.json'))
            H=sum(p.map(heads,[(P['pdf'],a,a+24) for a in range(1,n+1,25)]),[]); g2=G if w<'w2102' else json.load(open(w+'/glyphs.json',encoding='utf8'))
            C[w]=[[t,sig(I,g2,pn,y),next((m[2] for m in P['modes'] if m[0]==pn and abs(m[1]-y)<6),None)] for pn,x,y,t in H]
        json.dump(C,open(cf,'w',encoding='utf8'),ensure_ascii=False)
        pdf=open(f'w{K}/pdfpath.txt',encoding='utf8').read().strip(); n=fitz.open(pdf).page_count
        H=sum(p.map(heads,[(pdf,a,a+24) for a in range(1,n+1,25)]),[])
    tab={}
    for w in C:      # every booklet in the cache
        if w=='w'+K: continue
        for t,s,m in C[w]:
            if m: tab.setdefault((t,tuple(s)),{}).setdefault(m,[]).append(w)
    I=json.load(open(f'w{K}/imgs.json')); g2=json.load(open(f'w{K}/glyphs.json',encoding='utf8')); res=[]
    for pn,x,y,t in H:
        s=tuple(sig(I,g2,pn,y)); v=tab.get((t,s)); b=FIX.get(s) if v and len(v)>1 and FIX.get(s) in v else (list(v)[0] if v and len(v)==1 else None)
        print(pn,round(x),round(y),t,s,'->',b,'' if b else v); res.append([pn,round(y),b])
    json.dump(res,open(f'w{K}/modes_guess.json','w'))
