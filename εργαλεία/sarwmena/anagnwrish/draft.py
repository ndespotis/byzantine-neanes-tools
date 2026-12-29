import os,sys
from lyr import *; from seg import load; from gorg import fixg
os.makedirs('d',exist_ok=True); os.makedirs('ov',exist_ok=True)
def run(p):
    P=[x for x in page(p) if len(x[1])>2]; out=[]; b=load(p)[0]; ims=[]
    for n,(r,A) in enumerate(P,1):
        A=[g for g in A if not (g['tok']=='A' and g['b'].w<14)]
        q=[g['tok'].count('?') for g in A]; J=[k for k,v in enumerate(q) if v>=2]
        cut=10**6
        if J:
            if J[0]>len(A)*.3: cut=A[J[0]]['x']-10; A=A[:J[0]]
            else: A=[g for k,g in enumerate(A) if k not in J]
        A=fixg(A,b,r[0]); A0=A; d=[k for k,g in enumerate(A) if '.d2' in g['tok'] or '.d3' in g['tok']]
        if d and cut==10**6 and d[-1]>=len(A)-3 and d[-1]<len(A)-1: cut=A[d[-1]+1]['x']-5; A=A[:d[-1]+1]
        if len(A)<2: continue
        tail=''
        if cut<10**6 and A and re.search(r'\.d[123]',A[-1]['tok']):
            R_t=[g for g in A0 if g['x']>=cut]; ms=[g for g in R_t if g['tok'][:2]=='M=']
            tail=(' '+ms[-1]['tok'] if len(R_t)==1 and ms else '')+' END'
        ly=lyrics(p,r,A,cut); cap=''
        for i in bp.get(p,[])+byp[p]:
            _,x,y,w,h,a,m=C[i]
            if h>=52 and w>18 and r[0]+15<y+h/2<r[2]+20 and x<A[0]['x']+90 and w<90: 
                k=T.get(JL.get(i),'?'); cap=k if k.isupper() else '?'
        if cap and ly:
            out.append('# ?'); l0=ly[0]
            ly[0]=cap+'^'+(l0[len(cap):] if l0.startswith(cap) else l0)
        out.append(re.sub(r"(A\.k) OK (A O\.k)","\\1 OK.g \\2",re.sub(r'\.\?[it]','',' '.join(g['tok'] for g in A)))+tail); out.append('> '+' '.join(ly))
        y=r[0]; t=np.where(b[max(0,y-100):y+136,:]>0,0,255).astype(np.uint8); t=cv2.copyMakeBorder(t,0,38,0,0,cv2.BORDER_CONSTANT,value=228)
        H=t.shape[0]
        for k,g in enumerate(A): cv2.putText(t,g['tok'],(int(g['x']),H-(5 if k%2 else 20)),0,.72,0,1,cv2.LINE_AA)
        cv2.putText(t,str(n),(2,60),0,1.1,0,3); ims.append(t)
    W=ims[0].shape[1]; xs=np.where(b[:3300].sum(0)>25)[0]; x0=max(0,xs[0]-45); x1=min(W,xs[-1]+30)
    im=np.vstack(ims)[:,x0:x1]; s=1040/im.shape[1]; cv2.imwrite(f'ov/{p}.png',cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
    open(f'd/{p}.txt','w',encoding='utf8').write('\n'.join(out)+'\n'); return p
if __name__=='__main__':
    a,z=map(int,sys.argv[1].split('-'))
    for p in range(a,z+1): run(p)
