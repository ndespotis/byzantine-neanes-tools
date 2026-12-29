import re,numpy as np,cv2
R=re.compile(r'^(OK|OIK|OEK|OHK|ORK|OAK)(?!.*\.(g|dg|ar|gr))')
def fixg(A,b,y):
    """add .g/.gr to K compounds whose (broken) gorgon was not joined"""
    for g in A:
        t=g['tok']
        if not R.match(t): continue
        x0,x1=int(g['x'])-8,int(g['x1'])+45; Y0=max(0,y-95); c=(b[Y0:y+30,max(0,x0):x1]>0).astype(np.uint8)
        n,_,s,ce=cv2.connectedComponentsWithStats(c,connectivity=8)
        ol=[i for i in range(1,n) if s[i,2]>80 and s[i,3]<30]
        if not ol: continue
        o=min(ol,key=lambda i:abs(ce[i][1]-(y-Y0))); ot=s[o,1]; ox=s[o,0]+s[o,2]
        C=[i for i in range(1,n) if s[i,4]>=12 and ot-68<ce[i][1]<ot-4 and i!=o]
        T=[i for i in C if 12<=s[i,2]<=30 and 10<=s[i,3]<=30 and s[i,4]>120 and ce[i][0]<ox+6]
        P=[(i,j) for i in T for j in T if s[i,0]<s[j,0] and 12<ce[j][0]-ce[i][0]<34 and abs(ce[i][1]-ce[j][1])<8]
        J=[i for i in C if 34<=s[i,2]<=54 and 14<=s[i,3]<=34 and ce[i][0]<ox+6 and s[i,4]>400]   # both ticks joined
        if P: i,j=max(P,key=lambda q:ce[q[0]][1]); L,Rr,cy=s[i,0],s[j,0]+s[j,2],(ce[i][1]+ce[j][1])/2
        elif J:
            i=max(J,key=lambda q:ce[q][1]); L,Rr,cy=s[i,0],s[i,0]+s[i,2],ce[i][1]
            if s[i,3]>22 : cy=cy-3
        else: continue
        up=[k for k in C if ce[k][1]<cy-12 and L-6<ce[k][0]<Rr+16 and s[k,4]>=20]
        if not up: continue
        dot=[k for k in C if 5<=s[k,2]<=18 and 6<=s[k,3]<=22 and Rr+1<ce[k][0]<Rr+48 and abs(ce[k][1]-cy)<16]
        g['tok']=t+('.gr' if dot else '.g')
    return A
