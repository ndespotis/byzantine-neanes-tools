# page -> deskewed lines: [(neume baseline y, lyric baseline y)], components
import numpy as np,cv2,pickle,sys
from concurrent.futures import ProcessPoolExecutor
def load(p):
    a=cv2.imread(f'pg/{p}.png',0); b=(a<128).astype(np.uint8)
    best=None
    s=cv2.resize(b*255,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    h,w=s.shape
    for ang in np.arange(-1.6,1.61,.1):
        M=cv2.getRotationMatrix2D((w/2,h/2),ang,1); r=cv2.warpAffine(s,M,(w,h)); v=(np.diff(r.sum(1).astype(float))**2).sum()
        if best is None or v>best[0]: best=(v,ang)
    ang=best[1]; h,w=b.shape
    if abs(ang)>.05:
        M=cv2.getRotationMatrix2D((w/2,h/2),ang,1); b=(cv2.warpAffine(b*255,M,(w,h),flags=cv2.INTER_LINEAR)>127).astype(np.uint8)
    return b,ang
def seg(p):
    b,ang=load(p); n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8)
    C=[tuple(int(v) for v in st[i]) for i in range(1,n) if st[i][4]>=12]
    H=np.zeros(b.shape[0]+50)
    for x,y,w,h,a in C:
        if 18<=h<=36 and 10<=w<=60: H[y+h]+=1
    H=np.convolve(H,[.3,.7,1,1,1,1,1,.7,.3],'same')
    rows=[]
    T=H.copy()
    while T.max()>=5:
        y=int(T.argmax()); rows.append((y,T[y])); T[max(0,y-45):y+45]=0
    return p,ang,sorted(rows),C
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: R=list(e.map(seg,range(304,476)))
    pickle.dump(R,open(__import__('os').environ.get('OC','ocr')+'/seg.pkl','wb'))
    import glob
    for p,ang,rows,C in R:
        L=''
        if 0:
            t=open(f't/{p}.txt',encoding='utf8').read(); L=sum(l.startswith('>') for l in t.split('\n'))
        ys=[y for y,_ in rows]; print(p,round(ang,1),len(rows),L,np.diff(ys).tolist(),[int(v) for _,v in rows])
