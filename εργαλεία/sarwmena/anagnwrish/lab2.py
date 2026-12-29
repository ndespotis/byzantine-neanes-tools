import pickle,numpy as np,cv2,os,sys
from concurrent.futures import ProcessPoolExecutor
O=os.environ['OC']; C=pickle.load(open(O+'/comp.pkl','rb')); D=pickle.load(open(O+'/rows.pkl','rb'))
src=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/cl2.py',encoding='utf8').read(); exec(src[src.index('def feat'):src.index('def run')])
for w,f in(('N','n'),('L','l')):
    ce=np.load(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+f'/kentra_{f}.npy'); idx=[];X=[]
    for i,(p,x,y,W,h,a,m) in enumerate(C):
        if y<100: continue
        b=band(p,y,h)
        if b is None or b[1]!=w: continue
        idx.append(i); X.append(feat(m,W,h))
    X=np.array(X,np.float32); L=np.empty(len(X),int); c2=(ce**2).sum(1)
    for s in range(0,len(X),5000): q=X[s:s+5000]; L[s:s+5000]=(c2-2*q@ce.T).argmin(1)
    d=np.sqrt(((X-ce[L])**2).sum(1)); print(f,len(X),'dist',np.percentile(d,[50,90,97,99]).round(2)); pickle.dump((np.array(idx),L,ce),open(f'{O}/{f}.pkl','wb'))
