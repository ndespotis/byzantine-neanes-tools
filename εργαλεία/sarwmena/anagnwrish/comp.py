import pickle,numpy as np,cv2
from seg import load
from concurrent.futures import ProcessPoolExecutor
D=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/rows.pkl','rb'))
def f(p):
    b,ang=load(p); n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8); r=D[p][1]; out=[]
    ys=np.array([a[0] for a in r])
    for i in range(1,n):
        x,y,w,h,a=(int(v) for v in st[i])
        if a<25: continue
        cy=y+h/2
        k=int(np.argmin(np.abs(ys-(cy-0)))); 
        # neume band: from -105 above baseline to +80 below; lyric band  rest
        d=cy-ys[k]
        kk=[j for j in range(len(ys)) if -130<cy-ys[j]<165]
        if not kk: continue
        m=(lab[y:y+h,x:x+w]==i).astype(np.uint8)
        out.append((p,x,y,w,h,a,m))
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e: R=list(e.map(f,sorted(D)))
    C=[c for r in R for c in r]; pickle.dump(C,open(__import__('os').environ.get('OC','ocr')+'/comp.pkl','wb')); print(len(C))
