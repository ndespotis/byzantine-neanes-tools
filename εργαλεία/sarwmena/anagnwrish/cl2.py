import pickle,numpy as np,cv2,sys
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import PCA
C=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/comp.pkl','rb')); D=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/rows.pkl','rb'))
def feat(m,w,h):
    S=128; s=min(1,S/max(w,h)); im=np.zeros((S,S),np.float32); g=cv2.resize(m.astype(np.float32),(max(1,round(w*s)),max(1,round(h*s))),interpolation=cv2.INTER_AREA) if s<1 else m.astype(np.float32)
    im[4:4+g.shape[0],4:4+g.shape[1]]=g[:124,:124]; im=cv2.GaussianBlur(im,(7,7),0); f=cv2.resize(im,(32,32),interpolation=cv2.INTER_AREA).ravel(); n=np.linalg.norm(f)+1e-6
    return np.r_[f/n*1.0,np.log(w)*.8,np.log(h)*.8]
def band(p,y,h):
    cy=y+h/2
    for k,(ny,s,ly,ls) in enumerate(D[p][1]):
        if ny-130<cy<ly+22: 
            return k,('N' if cy<ly-46 else 'L')
    return None
def run(which,K,out):
    idx=[];X=[]
    for i,(p,x,y,w,h,a,m) in enumerate(C):
        if y<100: continue
        b=band(p,y,h)
        if b is None or b[1]!=which: continue
        idx.append(i); X.append(feat(m,w,h))
    X=np.array(X,np.float32); km=MiniBatchKMeans(K,n_init=2,random_state=1,batch_size=8192,max_iter=60).fit(X); L=km.labels_; cnt=np.bincount(L,minlength=K); order=np.argsort(-cnt); rank=np.argsort(order)
    print(which,len(X))
    o=np.full((((K+9)//10)*145,2300),255,np.uint8)
    for j,c in enumerate(order):
        I=np.where(L==c)[0]
        if not len(I): continue
        q=np.argsort(((X[I]-km.cluster_centers_[c])**2).sum(1)); yy,xx=j//10*145,j%10*230; cv2.putText(o,f'{j} n{cnt[c]}',(xx+3,yy+18),0,.6,0,2); x0=xx+4
        for z in (q[0],q[len(q)//2],q[int(len(q)*.95)]):
            m=C[idx[I[z]]][6][:118,:150]
            if x0+m.shape[1]>xx+229: continue
            o[yy+25:yy+25+m.shape[0],x0:x0+m.shape[1]]-=m*255; x0+=m.shape[1]+9
    cv2.imwrite(out+'.png',o); pickle.dump((np.array(idx),rank[L],km.cluster_centers_[order]),open(out+'.pkl','wb'))
run(sys.argv[1],int(sys.argv[2]),sys.argv[3])
