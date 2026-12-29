# nean.py YYMMDD [NN ...] : open every output in Neanes once (3 workers): compare each martyria's root sign with the book's,
# write rootSignOverride where the book prints another one, export the PDF to wID/r.   --keep : compare only, no override
import sys,json,os,time,glob,subprocess,threading,queue,collections
from concurrent.futures import ThreadPoolExecutor
A=[a for a in sys.argv[1:] if a!='--keep']; KEEP='--keep' in sys.argv; K=A[0]; W='w'+K; ONLY=A[1:]
from neanes_api import Neanes
EX={'g20':'Alpha','g47':'Squiggle','g79':'Tilt','g32':'SoftChromaticSquiggle','g38':'Legetos','g69':'AlphaDotted','g29':'DeltaDotted','g41':'Delta','g93':'SoftChromaticPaRootSign','g63':'Nana','g56':'Varys'}
NOTE={'g19':'Pa','g24':'Thi','g36':'Vou','g61':'Ni','g64':'Ga','g68':'Ke','g55':'Zo'}
def book(mg):
    if 'g41' in mg and 'g24' in mg: return 'Delta'
    w=[EX[g] for g in mg if g in EX]; return w[0] if len(w)==1 else None
def work(N,f,M,again=False):
    n=os.path.basename(f); d=N.open(f); i=d['documentId']; X=[]; off=0; R=[]; ed=0
    while M:
        r=N.tool('get_elements',documentId=i,offset=off,limit=500,properties=['note','rootSign','fthora','secondaryFthora'])['result']; X+=r.get('elements') or r.get('items'); off=r.get('nextOffset')
        if not off: break
    J0=json.load(open(f,encoding='utf8'))['staff']['elements']; LN={k:(p,y) for k,p,y in json.load(open(f'{W}/lines/{n}.json'))} if os.path.exists(f'{W}/lines/{n}.json') else {}
    if M and len(J0)-len(X) in (0,1):      # a fthora that Neanes does not accept on that note is hidden silently
        for k,(a,b) in enumerate(zip(J0,X)):
            for q in ('fthora','secondaryFthora'):
                if a.get(q) and a['elementType'] in ('Note','Martyria') and not b['properties'].get(q): R.append(('FTHORA',n[:12],*LN.get(k,()),a['elementType'],a.get('lyrics'),a[q]))
    elif M: R.append(('ERR elements',n,len(X),len(J0)))
    if any(r[0]=='FTHORA' for r in R) and not KEEP and not again:      # page setting that lets a fthora stand on any note, as the book prints it; then compare again
        J=json.load(open(f,encoding='utf8')); J['pageSetup']['noFthoraRestrictions']=True; json.dump(J,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=1)
        N.tool('close_document',documentId=i,expectedRevision=d['revision'])
        return [('fthora set free',*r[1:]) for r in R if r[0]=='FTHORA']+work(N,f,M,True)
    X=[e['properties'] for e in X if e['elementType']=='Martyria']
    if len(X)!=len(M): R.append(('ERR',n,len(X),len(M)))
    else:
        J=json.load(open(f,encoding='utf8')); E=[e for e in J['staff']['elements'] if e['elementType']=='Martyria']
        for e,x,m in zip(E,X,M):
            if not m[0]: continue
            w=book(m[0]); nt=[NOTE[g] for g in m[0] if g in NOTE]; got=x['note'].replace('Low','').replace('High','')
            if len(nt)==1 and nt[0]!=got: R.append(('NOTE',n[:12],m[1],m[2],m[0],x['note'],x['rootSign'])); continue
            if w and x['rootSign'].replace('Low','')!=w and not(w=='Alpha' and x['rootSign'].startswith('AlphaDotted')):
                R.append(('root',n[:12],m[1],m[2],nt,'book',w,'neanes',x['rootSign']))
                if not KEEP: e['rootSignOverride']=w; ed+=1
        if ed:
            json.dump(J,open(f,'w',encoding='utf8'),ensure_ascii=False,indent=1); N.tool('close_document',documentId=i,expectedRevision=d['revision']); d=N.open(f); i=d['documentId']
    x=N.tool('export_pdf',documentId=i,expectedRevision=d['revision'],filePath=os.path.abspath(f'{W}/r/{n[:-5]}.pdf'),overwrite=True)
    if not x.get('success'): R.append(('EXPORT',n,str(x)[:300]))
    N.tool('close_document',documentId=i,expectedRevision=d['revision'])
    return R
if __name__=='__main__':
    os.makedirs(W+'/r',exist_ok=True); MJ=json.load(open(W+'/mart.json',encoding='utf8')); Q=queue.Queue(); R=[]
    for f in sorted(glob.glob(f'out{K}/*.byzx'),key=lambda f:-os.path.getsize(f)):
        if not ONLY or os.path.basename(f)[:2] in ONLY: Q.put(f)
    def loop(_):
        N=Neanes()
        try:
            while True:
                try: f=Q.get_nowait()
                except queue.Empty: return
                try: R.extend(work(N,f,MJ.get(os.path.basename(f),[])))
                except Exception as e: R.append(('ERR',f,repr(e)[:300]))
        finally: N.close()
    with ThreadPoolExecutor(3) as p: list(p.map(loop,range(3)))
    R=[r for r in R]; json.dump(R,open(W+'/nean.json','w'),ensure_ascii=False)
    for r in sorted((r for r in R if r[0]!='root'),key=str): print(*r)
    T=collections.defaultdict(list)
    for r in R:
        if r[0]=='root': T[(r[1],*r[4],r[6],r[8])].append(tuple(r[2]))
    for k,v in sorted(T.items()): print(len(v),*k,sorted(v)[:4])
