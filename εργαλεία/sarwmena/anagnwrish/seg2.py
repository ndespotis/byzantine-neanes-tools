import pickle,numpy as np,sys
from seg import seg
from concurrent.futures import ProcessPoolExecutor
def rows(C,hgt=3600):
    H=np.zeros(hgt); T=np.zeros(hgt)
    for x,y,w,h,a in C:
        if 85<=w<=140 and h<=26 and a/(w*h)>.35: H[y+h//2]+=1     # oligon / ison body
        elif 85<=w<=130 and 26<h<=46 and a/(w*h)<.5: H[y+h-9]+=.8   # ison with hook
        elif 34<=w<=52 and 26<=h<=42: H[y+h//2]+=.5
        if 18<=h<=36 and 10<=w<=60: T[y+h]+=1
    k=np.ones(17); k[:3]=k[-3:]=.6
    H=np.convolve(H,k,'same'); T=np.convolve(T,[.3,.7,1,1,1,1,1,.7,.3],'same')
    R=[]; G=H.copy()
    while G.max()>=1.8:
        y=int(G.argmax()); R.append([y,round(float(G[y]),1)]); G[max(0,y-120):y+120]=0
    R.sort(); out=[]
    for y,s in R:
        z=T[y+65:y+135]; ly=y+65+int(z.argmax()); out.append((y,s,ly,round(float(z.max()),1)))
    return out
if __name__=='__main__':
    R=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/seg.pkl','rb')); D={}
    for p,ang,_,C in R:
        r=rows(C); D[p]=(ang,r); 
        L=''
        if 0: L=sum(l.startswith('>') for l in open(f't/{p}.txt',encoding='utf8'))
        ys=[a[0] for a in r]; print(p,len(r),L,'gaps',np.diff(ys).tolist(),'ly',[a[2]-a[0] for a in r],'weak',[(i+1,a[1],a[3]) for i,a in enumerate(r) if a[1]<5 or a[3]<8])
    pickle.dump(D,open(__import__('os').environ.get('OC','ocr')+'/rows.pkl','wb'))
