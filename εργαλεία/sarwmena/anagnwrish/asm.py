# assemble neume tokens per line from labelled components
import pickle,numpy as np,re,sys,os,cv2
C=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/comp.pkl','rb')); D=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/rows.pkl','rb')); I_,L_,_=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/n.pkl','rb'))
def S(s): return [int(x) for x in s.split()]
LAB={}
for c,s in dict(O='0 1 2 4 14 18 19 28 83 84 86 98',KL='3 6 10 15 27 48 76 120',A='5 9 11 16 17 20 23 24 26 30 31 33 37 57 70 78 91 94 117',G='7 29 34 36 42 49 63 138',
  I='8 12 21 22 52 58 60 79 87 93 101 103 112',S1='13 25 32 35 41 45 47 61 77 89',DOT='38 51 64 72 85 95 118',E='39 54',K2='40 59 92',K2G='44',SL='43 56',AN='46 67 80',PS='50 62 88 97 99',
  P='53 55 69',MD='65 108',V='66 74 81 82 90 100 102',MP='68',HD='71 106',MX='73',MB='75',OK='96 105',HY='107 139',FT='109 140 144 104',MN='110 116',HM='115 122',HT='114',RE='121',
  FK='130',FH='131',FF='132',FS='135',OKP='142',DG='146',AR='149',LET='111 113 123 124 125 126 128 133 134 136 137 141 143 145',X='119 127 129 148',PSHM='147').items():
    for v in S(s): LAB[v]=c
lab={int(i):LAB[int(l)] for i,l in zip(I_,L_)}
class K:
    def __init__(s,c,x,y,w,h,a,i=-1): s.c=c;s.x=x;s.y=y;s.w=w;s.h=h;s.a=a;s.i=i;s.used=False
    x1=property(lambda s:s.x+s.w); y1=property(lambda s:s.y+s.h); cx=property(lambda s:s.x+s.w/2); cy=property(lambda s:s.y+s.h/2)
    def __repr__(s): return f'{s.c}({s.x},{s.y},{s.w}x{s.h})'
byp={}
for i,c in enumerate(C):
    if i in lab: byp.setdefault(c[0],[]).append(i)
def rowsof(p):
    H=np.zeros(3700)
    for i in byp[p]:
        _,x,y,w,h,a,m=C[i]; c=lab[i]
        z={'O':(1,h/2),'I':(1,h-9),'A':(.6,h/2),'E':(1,h/2),'P':(1,h/2)}.get(c)
        if z and (c not in 'OI' or w>85): H[int(y+z[1])]+=z[0]
    k=np.ones(19); k[:3]=k[-3:]=.6; H=np.convolve(H,k,'same'); T=np.zeros(3700)
    for c in C_[p]:
        if 18<=c[4]<=36 and 10<=c[3]<=60: T[c[2]+c[4]]+=1
    T=np.convolve(T,[.3,.7,1,1,1,1,1,.7,.3],'same'); R=[]
    while H.max()>=2.2:
        y=int(H.argmax()); R.append((y,round(float(H[y]),1))); H[max(0,y-125):y+125]=0
    R.sort(); return [(y,v,y+65+int(T[y+65:y+140].argmax()),float(T[y+65:y+140].max())) for y,v in R]
C_={}
for c in C: C_.setdefault(c[0],[]).append(c)
def prep(p):
    rows=rowsof(p); R=[[] for _ in rows]
    for i in byp[p]:
        _,x,y,w,h,a,m=C[i]; c=lab[i]; cy=y+h/2
        k=min(range(len(rows)),key=lambda k:abs(cy-(rows[k][0]+5)) if rows[k][0]-130<cy<rows[k][2]+25 else 1e6)
        base=rows[k][0]
        if c=='PSHM': c='PS' if h>30 else 'HM'
        if c in('O','OK','PS','AN','HM') and w>150:   # touching neighbours: cut where ink is thinnest
            col=m.sum(0); z=[q for q in range(60,w-45)]; q=min(z,key=lambda q:(col[q],abs(q-w/2)))
            for u,v in((0,q),(q,w)):
                mm=m[:,u:v]; yy=np.where(mm.any(1))[0]
                if not len(yy): continue
                h2=yy[-1]-yy[0]+1; ww=v-u; c2='O' if ww>85 and h2<28 else 'I' if ww>85 and h2<44 else 'E' if h2>34 and ww>55 else 'A' if ww<62 else 'O'
                R[k].append(K(c2,x+u,y+yy[0],ww,h2,int(mm.sum()),i))
            continue
        if c=='O' and w<34: c='X'
        if c=='PS' and 80<w<=150:
            z=m[:,int(w*.3):int(w*.62)]; tp=np.sort([np.where(z[:,q])[0].min() if z[:,q].any() else h for q in range(z.shape[1])])[z.shape[1]//4]/h
            if tp<.46: R[k].append(K('KL',x+int(w*.35),y+4,30,16,a,i))
        if c in('S1','LET','MX','FT','HD','MN','MD') and 14<h<40 and 12<w<34:
            cn,hr=cv2.findContours(np.pad(m,1),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE); hs=[q for q,z in zip(cn,hr[0]) if z[3]>=0 and cv2.contourArea(q)>8]
            if c=='S1' and hs and cy>base+20: c='MD'
            if c in('MD','LET') and hs and 27<=h<=40 and w<26 and cy>base+15 and m[-3:].mean()<.62: c='MB'
        if c=='DOT' and (a<42 or cy>base+62): c='X'
        if c in('FT','HD') and m.shape[0]>14:
            cn,hr=cv2.findContours(np.pad(m,1),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE); ho=sum(cv2.contourArea(q)>8 for q,z in zip(cn,hr[0]) if z[3]>=0)
            if c=='FT' and not ho and cy>base+8:
                rr=m[int(h*.75)]; c='MP' if w>=26 and (np.diff(np.r_[0,rr,0])==1).sum()==2 else 'SH'
            elif c=='FT' and ho:
                q=max([q for q,z in zip(cn,hr[0]) if z[3]>=0],key=cv2.contourArea); mo=cv2.moments(q); hx=(mo['m10']/max(mo['m00'],1)-1)/w; hy=(mo['m01']/max(mo['m00'],1)-1)/h
                c='FC' if abs(hx-.5)<.12 and abs(hy-.5)<.13 else 'FL' if hx>.5 else 'SH'
        if c in('FT','HD','FK','FC','FL','SH','FS','LET') and (c!='LET' or 28<=h<=44 and abs(cy-base)<75) and 24<=h<=62 and w<=30 and h/w>1.25:
            cn,hr=cv2.findContours(np.pad(m,1),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE); q=[q for q,z in zip(cn,hr[0]) if z[3]>=0 and cv2.contourArea(q)>12]
            if q:
                q=max(q,key=cv2.contourArea); mo=cv2.moments(q); hx=(mo['m10']/mo['m00']-1)/w; hy=(mo['m01']/mo['m00']-1)/h
                if abs(hx-.5)<.17: c='FK' if hy>.56 else 'FP' if hy<.44 else 'FG'
        if c=='AN':   # hapli touching the antikenoma
            lo=[y+q for q in range(h)]; z=m[:, int(w*.3):int(w*.72)]; th=z.sum(0)
            top=np.array([np.where(z[:,q])[0].min() if z[:,q].any() else 99 for q in range(z.shape[1])]); bot=np.array([np.where(z[:,q])[0].max() if z[:,q].any() else 0 for q in range(z.shape[1])])
            if (bot-top>11).sum()>=5: R[k].append(K('DOT',x+int(w*.3)+int(np.argmax(bot-top)),y+14,9,9,60,i))
        if c in('O','OK') and 88<w<=150:
            z=m[:,int(w*.45):]; ht=[(np.where(z[:,q])[0].max() if z[:,q].any() else 0) for q in range(z.shape[1])]; bar=np.median([np.where(m[:,q])[0].max() for q in range(6,int(w*.4)) if m[:,q].any()]+[12])
            bl=sum(v>bar+7 for v in ht)
            if bl>=12: R[k]+=[K('O',x,y,w,16,a,i),K('K2' if bl>=33 else 'K1',x+w-20-bl//2,y+16,max(bl,20),18,a,i)]; continue
            if c=='OK': c='O'
        if c=='OK': R[k]+=[K('O',x,y,w,16,a,i),K('K2',x+w-48,y+16,46,18,a,i)]; continue
        if c=='OKP': R[k]+=[K('O',x,y,w,16,a,i),K('K1',x+w-60,y+16,26,18,a,i),K('PS',x,y+30,w,30,a,i)]; continue
        if c=='K2G': R[k]+=[K('K2',x,y+14,w,h-14,a,i),K('G',x+w-36,y,34,14,a,i)]; continue
        if c in('S1','SL') and h<17: c='DOT' if w<=16 else 'S1'
        R[k].append(K(c,x,y,w,h,a,i))
    return rows,R
def line(row,ks):
    b=row[0]; ks=[k for k in ks if k.c!='X']
    # ison head + thin body
    for h in [k for k in ks if k.c=='HD']:
        o=[k for k in ks if k.c=='O' and -10<k.x-h.x<36 and 0<k.cy-h.cy<40]
        if o: o[0].c='I'; o[0].w+=o[0].x-h.x; o[0].x=h.x; h.used=True
    ks=[k for k in ks if k.c!='HD']
    for k in ks:
        if k.c=='SL' and k.cy>b+17: k.c='SH'
        if k.c=='SL' and k.cy<b-20 and k.h<24: k.c='KL'
    # pairs of strokes
    s=sorted([k for k in ks if k.c=='S1'],key=lambda k:k.x); i=0; new=[]
    while i<len(s):
        if i+1<len(s) and s[i+1].x-s[i].x<50 and abs(s[i+1].cy-s[i].cy)<14:
            q=s[i];r=s[i+1]; new.append(K('K2',q.x,min(q.y,r.y),r.x1-q.x,max(q.y1,r.y1)-min(q.y,r.y),0)); i+=2
        else: s[i].c='K1' if s[i].w<29 else 'K2'; new.append(s[i]); i+=1
    ks=[k for k in ks if k.c!='S1']+new
    body=[k for k in ks if (k.c in'OIPEA' or k.c in('RE','V','K2','K1','SL')) ]
    big=[k for k in body if (k.c=='O' and k.w>80 or k.c=='P') and abs(k.cy-b)<(48 if k.c=='P' else 36) and not (k.c=='O' and any(q.c=='P' and q.x-12<k.cx<q.x1+12 and 14<q.cy-k.cy<70 for q in ks))]
    N=[]
    def inside(k,o,t=8): return o.x-t<k.cx<o.x1+t
    for o in big:
        g=dict(b=o,up=[],dn=[],x=o.x,x1=o.x1); N.append(g)
    for k in ks:
        if any(k is g['b'] for g in N) or k.c=='V': continue
        c=[g for g in N if inside(k,g['b'])]
        if not c: continue
        g=min(c,key=lambda g:abs(k.cx-(g['x']+g['x1'])/2)); o=g['b']
        if k.c in('O','I','E','A','RE','SL') :
            if k.y1<=o.y+(20 if o.c=='P' else 10) and k.cy<o.cy-14: g['up'].append(k); k.used=True
        elif k.c in('K2','K1'):
            if k.cy<o.cy-10: g['up'].append(k); k.used=True
            elif k.cy>o.cy+8: g['dn'].append(k); k.used=True
    IAs=[]
    for a in [k for k in ks if k.c=='A' and not k.used and 18<k.cy-b<75]:
        c=[k for k in ks if k.c=='I' and k.w>85 and inside(a,k) and abs(k.cy-b)<30]
        if c: IAs.append(c[0]); a.used=True
    for k in body:
        if k.used or any(k is g['b'] for g in N) or abs(k.cy-b)>45: continue
        if k.c in('O',) and k.w<=80: continue
        N.append(dict(b=k,up=[],dn=[],x=k.x,x1=k.x1)); k.used=True
    N.sort(key=lambda g:g['x']); out=[]
    # merge A + slanted stroke -> H ; O + single stroke after -> Ok
    for g in N:
        k=g['b']
        if k.c=='SL': k.c='H'
        if k.c=='K1' and out and out[-1]['b'].c=='O' and k.x-out[-1]['x1']<30: out[-1]['kr']=1; out[-1]['x1']=k.x1; continue
        if k.c=='E' and out and out[-1]['b'].c=='A' and k.x-out[-1]['x1']<14 and not out[-1]['up']: out[-1]['b'].c='RUN'; out[-1]['b'].w=k.x1-out[-1]['b'].x; out[-1]['x1']=k.x1; continue
        out.append(g)
    N=[]
    for g in out:
        if g['b'].c=='O' and any(q.c=='E' for q in g['up']) and N and N[-1]['b'].c=='A' and N[-1]['b'].cy<g['b'].cy-22 and g['x']-N[-1]['x1']<16: a=N.pop(); g['up'].append(a['b']); g['rk']=1; g['x']=a['x']
        N.append(g)
    for g in N:
        k=g['b']; u=[q.c for q in sorted(g['up'],key=lambda q:q.x)]; d=[q.c for q in g['dn']]
        if k.c=='O':
            t='O'; hy='SL' in u
            if 'K2' in u: t='ORK' if g.get('rk') else 'OHK' if hy else 'OAK' if 'A' in u else 'OIK' if 'I' in u else 'OEK' if 'E' in u else 'ORK' if 'RE' in u else 'OIK' if 'O' in u else 'OK'
            elif 'K2' in d: t='Ob' if 0 and any(q.i>0 and lab.get(q.i)=='OK' for q in g['dn'] if q.c=='K2') and any(q.c=='PS' and inside(q,k,20) for q in ks) else 'KO'
            elif 'K1' in u: t='Oa'
            elif 'K1' in d: t='KO' if any(q.c=='AN' and inside(q,k,25) for q in ks) and not any(q.c=='PS' and inside(q,k,20) for q in ks) else 'Ob'
            elif 'A' in u: t='OA'
            elif 'I' in u: t='OI'
            elif g.get('kr'): t='Ok'
            if t=='OK' and g.get('kr'): t='OMK'
        elif k.c=='P': t='PRE' if 'RE' in u else 'PEA' if 'E' in u and 'A' in u else 'PE' if 'E' in u else 'PA' if 'A' in u else 'PI' if 'I' in u else 'PO' if 'O' in u else 'PK' if 'K1' in u or 'SL' in u else 'P'
        else: t={'K2':'Kk','K1':'A','RE':'EA','RUN':'RE'}.get(k.c,k.c)
        if any(k is q for q in IAs): t='IA'
        g['t']=t; g['m']=[]
    notes=[g for g in N if g['t'] not in('V',)]
    def near(k,f=None,left=False):
        c=[g for g in notes if f is None or f(g)]
        if not c: return None
        def d(g):
            if g['x']-3<=k.cx<=g['x1']+3: return abs(k.cx-(g['x']+g['x1'])/2)*.01
            return min(abs(k.cx-g['x']),abs(k.cx-g['x1']))
        return min(c,key=d)
    for k in ks:
        if k.used or any(k is g['b'] for g in N): continue
        up=k.cy<b-8; g=near(k)
        if g is None: continue
        q=None
        if k.c=='KL': q='k' if up else 'kb'
        elif k.c=='G': q='g' if up else 'gb'
        elif k.c=='AR': q='ar' if up else 'gb'
        elif k.c=='DG': q='dg'
        elif k.c=='PS': q='ps'
        elif k.c=='AN': q='an'
        elif k.c=='HM': q='hm'
        elif k.c=='HT':
            q='het'; c=[g for g in notes if g['x']<=k.x+25]; g=c[-1] if c else g
        elif k.c=='HY': q='HY'
        elif k.c=='DOT': q='dt' if up else 'd'
        elif k.c in('FC','FL','SH','FK','FP','FG','FH','FF','FS','FT'): q='sh' if k.c=='SH' else 'fl' if k.c=='FL' else {'FC':'fHΔ','FK':'fΚ','FP':'fΠ','FG':'fΓ','FH':'fHΠ','FF':'fSΔ','FS':'fΔ','FT':'fT?'}[k.c]
        elif k.c=='LET' and abs(k.cy-b)<50 : q='?'
        if q: g['m'].append((q,k)); k.used=True
    for g in notes:
        m=g['m']; q=[a for a,_ in m]; o=g['b']; t=g['t']; mm=[]
        hy=[k for a,k in m if a=='HY']
        if hy and t in('O','P','Oa','PK','OK','Ob','Ok','OI'):
            ka=[k for k in g['up'] if k.c in('K1','SL')]
            if len(hy)>1: t={'O':'OHH','OK':'OKHH','P':'PHH'}.get(t,t)
            elif t in('Oa','PK','Ob','Ok'): t=t[0]+('Hv' if ka and abs(ka[0].cx-hy[0].cx)<22 else 'Hh')
            elif t=='OK': t='OHK'+('r' if hy[0].cx>o.cx else 'l')
            else: t=t[0]+'H'+('r' if hy[0].cx>o.cx else 'l')
        gs=[k for a,k in m if a in('g',)]
        dt=[k for a,k in m if a=='dt']
        if 'k' in q: mm.append('k')
        if 'kb' in q: mm.append('kb')
        if gs:
            z=max(gs,key=lambda k:k.cx); s='g'
            if any(-5<k.x-z.x1<38 or z.x-5<k.cx<z.x1+16 for k in dt): s='gr'
            elif any(0<z.x-k.x1<14 for k in dt): s='gl'
            mm.append(s)
            if len(gs)>1: mm.append('g2')
        for a in('gb','ar','dg','an','ps','hm','het'):
            if a in q: mm.append(a)
        n=sum(2 if k.w>18 else 1 for a,k in m if a=='d')
        if n: mm.append('d%d'%min(n,3))
        for a,k in m:
            if a[0]=='f' or a=='sh': mm.append(a)
            if a=='?': mm.append(a+('t' if k.cy<b-8 else 'b'))
        g['tok']='.'.join([t]+mm)
    # broken ison: a loose dot above the left end of a flat "oligon"
    if notes:
        global IMG
        if IMG[0]!=CUR[0]: IMG=[CUR[0],load_(CUR[0])[0]]
        im_=IMG[1]
        for g in notes:
            k=g['b']
            if g['tok'].split('.')[0]=='O' and k.c=='O' and k.w<=120:
                x0=int(k.x); y0=int(k.y); z=im_[y0-24:y0-3, x0-14:x0+6]
                if z.size and 4<z.sum()<140 and im_[y0-40:y0-24, x0-14:x0+6].sum()<4: g['tok']+='.?i'
    # martyries
    M=[]
    def over(k): return [g for g in notes if g['x']-6<k.cx<g['x1']+6 and k.cx<g['b'].x1+8]
    for k in ks:
        if k.c=='LET' and 36<k.h<62 and 15<k.w<36 and k.cy>b+2 and k.y1<b+85 and k.y>b-22 and not any(g['x']<k.cx<g['x1'] for g in notes):
            D_=[j for j in bpL.get(CUR[0],[]) if JLL[j]==163 and abs(C[j][1]+C[j][3]/2-k.cx)<45 and 0<C[j][2]-b<140]
            M.append(dict(x=k.x-20,x1=k.x1+20,tok='M=Δ' if D_ else 'M=Κ',k=k,b=k)); k.used=True
            for g in notes: g['tok']='.'.join(q for q in g['tok'].split('.') if not (q[0]=='?' and any(z is k for _,z in g['m'])))
    for k in ks:
        if k.used: continue
        n={'MD':'Δ','MP':'Π','MB':'Β','MN':'Ν','MX':'Κ'}.get(k.c)
        if n in('Δ','Β') and k.i>=0:
            mm_=C[k.i][6]; w_=[np.where(z)[0].max()-np.where(z)[0].min()+1 for z in mm_ if z.any()]; n='Β' if k.h>=33 or w_[len(w_)//4]/k.w>=.64 else 'Δ'
        if n and k.h<48 and b-110<k.cy<b+75:
            o=over(k); f=[g for g in o if '.f' in g['tok']]
            if f: f[0]['tok']+='.n'+('i' if n=='Δ' else n.lower()); k.used=True; continue
            if k.cy>b+5 and not (n=='Π' and o and o[0]['b'].c=='A') and not any(abs(q['x']+20-k.x)<30 for q in M): M.append(dict(x=k.x-20,x1=k.x1+20,tok='M='+n,k=k,b=k)); k.used=True
            elif n=='Π' and o and o[0]['b'].c=='A' and k.cy>b+5: o[0]['tok']+='.sh'
    for q in M:
        for j in bpL.get(CUR[0],[]):
            if JLL[j] in(213,255) and abs(C[j][1]+C[j][3]/2-q['k'].cx)<40 and 0<C[j][2]-b<140: q['tok']+='.fHΔ'
    for g in list(notes):
        for a,k in g['m']:
            if a=='gb' and lab.get(k.i)=='G' and k.h>22 and not (g['x']-2<k.cx<g['x1']+4 and k.cy<b+58): M.append(dict(x=k.x-10,x1=k.x1+10,tok='M=Γ',k=k,b=k)); g['tok']=g['tok'].replace('.gb','')
    A=[dict(x=g['x'],x1=g['x1'],tok='V',b=g['b']) if g['t']=='V' else g for g in N]+M
    A.sort(key=lambda g:g['x']+(0 if g['tok'][0]!='M' else 10))
    return A
CUR=[0]; IMG=[0,None]
from seg import load as load_
JLL={int(j):int(m) for j,m in zip(*pickle.load(open(__import__('os').environ.get('OC','ocr')+'/l.pkl','rb'))[:2])}
bpL={}
for j in JLL: bpL.setdefault(C[j][0],[]).append(j)
def page(p):
    CUR[0]=p
    rows,R=prep(p); return [(row,line(row,ks)) for row,ks in zip(rows,R)]
if __name__=='__main__':
    import difflib
    tot=err=0; from collections import Counter; cf=Counter(); LO={}
    for p in range(196,217):
        gt=[l.split() for l in open(f't/{p}.txt',encoding='utf8') if l.strip() and l[0] not in'#>/']
        pr=[[g['tok'] for g in A] for row,A in page(p) if len(A)>1]
        nm=lambda t:t.replace('g2.gr','gr.g2').replace('.ps.k','.k.ps') if 0 else re.sub(r'\.(fGS|fGF|f\w+|n\w)','',t.replace('hmc','hm')).replace('^','')
        a=[nm(t).replace('g2.gr','gr.g2').replace('.ps.k','.k.ps') for l in gt for t in l if t not in('END','X') and t[:2] not in('T=','RU')]; q=[re.sub(r'\.(f\w+|\?\w)','',t) for l in pr for t in l]
        if len(gt)!=len(pr): print('LINES',p,len(gt),len(pr))
        sm=difflib.SequenceMatcher(None,a,q,autojunk=False); e=0
        loc=[(p,n+1) for n,l in enumerate(gt) for t in l if t not in('END','X') and t[:2] not in('T=','RU')]
        for op,i,j,k,l in sm.get_opcodes():
            if op!='equal': e+=max(j-i,l-k); kk=(' '.join(a[i:j]),' '.join(q[k:l])); cf[kk]+=1; LO.setdefault(kk,[]).append(loc[min(i,len(loc)-1)])
        tot+=len(a); err+=e; print(p,len(a),e,end=' | ')
    print('\nTOTAL',tot,err)
    for (x,y),n in cf.most_common(int(sys.argv[1])): print(n,'|',x,'->',y,LO[(x,y)][:3])
