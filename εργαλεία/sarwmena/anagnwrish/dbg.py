import sys; from asm import *; import cv2; from seg import load
# dbg.py page.line ... : crop with token labels
ims=[]
for a in sys.argv[2:]:
    p,n=a.split('.'); p=int(p); P=[x for x in page(p) if len(x[1])>1]; row,A=P[int(n)-1]; b=load(p)[0]; y=row[0]
    t=np.where(b[y-115:y+150,:]>0,0,255).astype(np.uint8); t=cv2.copyMakeBorder(t,0,30,0,0,cv2.BORDER_CONSTANT,value=230)
    for k,g in enumerate(A): cv2.putText(t,g['tok'],(g['x'],278-(12 if k%2 else 0)),0,.42,0,1)
    cv2.putText(t,a,(2,30),0,.7,0,2); xs=[g['x'] for g in A]; ims.append(t[:,max(0,min(xs)-60):][:,:2150])
W=max(i.shape[1] for i in ims); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(i,0,4,0,W-i.shape[1],cv2.BORDER_CONSTANT,value=0) for i in ims]))
