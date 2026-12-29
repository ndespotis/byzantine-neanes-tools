from asm import *
J_,M_,_=pickle.load(open(__import__('os').environ.get('OC','ocr')+'/l.pkl','rb')); T={}
for ch,s in {'α':'0 2 4 8 11 19 22 39 47 55 66 67 71 102 105 110 159','ι':'1 3 30 32 38 45 79 81 88 100 103 104 106 109 135 170 253','ε':'5 6 7 9 10 14 15 23 52 68 73 96','ο':'12 16 17 24 25 48 54 60 78 85 108 118 146 148 152 200',
 'ν':'13 27 37 41 56 65 77 101 127 136 145 150 174','τ':'18 33 44 75 76 90 93 113 151 186 197','η':'20 36 42 51 57 58 117 126 219','ρ':'21 26 31 61 74','ς':'28 34 40 46 69','μ':'29 63 80 83','π':'35 62 95 111','υ':'43 72 86 92 130 131 139 144',
 'κ':'49 50 64 133','ω':'53 82 87 97 112 119 137 142 149 166 176 214 215','λ':'59 122 124 143','σ':'70 89 94 98 99 114 141','δ':'84 91','γ':'115 121 123 168','ξ':'116','χ':'120 132 173','ου':'128 134 192 194 199 204','φ':'129 164 212','β':'138 158',
 'θ':'155 157 161 162 210','Θ':'167','Δ':'163','Ε':'171','ψ':'177','ζ':'178','Π':'182 198','Α':'188 230','Χ':'191','Η':'195 206','Κ':'211','Σ':'228','Ι':'225 227','Ο':'238 254','Ν':'245','Τ':'250','Μ':'244','στ':'243','(':'172 175 190','):':'220 229',
 'τη':'193','σθ':'242','κα':'241','θη':'239','σο':'222','ως':'224','πν':'256','ρι':'258','δο':'231','σκ':'235','συ':'218'}.items():
    for v in s.split(): T[int(v)]=ch
R_=set(map(int,'107 125 140 154 156 160 189 202 203 232 248 249'.split()))
JL={int(j):int(m) for j,m in zip(J_,M_)}
bp={}
for j in JL: bp.setdefault(C[j][0],[]).append(j)
def lyrics(p,row,A,cut=10**6):
    ly=row[2]; L=[]
    for j in bp.get(p,[]):
        _,x,y,w,h,a,m=C[j]; cy=y+h/2
        if not ly-60<cy<ly+30 or x>cut: continue
        k=JL[j]; 
        if k in R_ and not(k==156 and h>60): continue
        c=T.get(k)
        if c is None or (h<17 and c not in'():'): continue
        if c in 'ΕΔΑ' and h<56:
            cn,hr=cv2.findContours(np.pad(m,1),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE); nh=sum(z[3]>=0 and cv2.contourArea(q)>6 for q,z in zip(cn,hr[0]))
            if c=='Ε': c='Β' if nh==2 else 'Ε' if m[-6:,w//2:].sum()>20 else 'Γ'
            elif c=='Δ' or c=='Α': c='Λ' if not nh else 'Δ' if m[-4:].mean()>.75 else 'Α'
        L.append([x,x+w,c])
    for j in byp[p]:
        pass
    L.sort(); 
    i=0; Q=[]
    while i<len(L):
        if L[i][2] in('(',):
            if i+1<len(L) and L[i+1][0]-L[i][1]<12 and L[i+1][2] in('(','):'): Q.append([L[i][0],L[i+1][1],'ου']); i+=2; continue
            i+=1; continue
        if L[i][2]=='):': i+=1; continue
        Q.append(L[i]); i+=1
    G=[]
    for x,x1,c in Q:
        if G and x-G[-1][1]<9 and not (c.isupper()and G[-1][2][-1:].islower()): G[-1][1]=x1; G[-1][2]+=c
        else: G.append([x,x1,c])
    V='αειουηω'; DI={'αι','ει','οι','υι','αυ','ευ','ου','ηυ'}
    def nuc(s):
        n=0;i=0;z=s.lower()
        while i<len(z):
            if z[i:i+2] in DI: n+=1;i+=2
            elif z[i] in V: n+=1;i+=1
            else: i+=1
        return n
    # join pieces without vowel
    H=[]
    for g in G:
        if H and nuc(H[-1][2])==0 and g[0]-H[-1][1]<26: H[-1][1]=g[1]; H[-1][2]+=g[2]
        elif H and nuc(g[2])==0 and g[0]-H[-1][1]<18: H[-1][1]=g[1]; H[-1][2]+=g[2]
        else: H.append(g)
    G=[g for g in H if nuc(g[2]) or len(g[2])>1]
    # split chunks with several syllables
    def split(g):
        s=g[2]; z=s.lower(); n=[];i=0
        while i<len(z):
            if z[i:i+2] in DI: n.append((i,i+2));i+=2
            elif z[i] in V: n.append((i,i+1));i+=1
            else: i+=1
        if len(n)<2: return [g]
        cuts=[]
        for a,b in zip(n,n[1:]):
            k=b[0]-a[1]; c=a[1] if k<=1 else (a[1]+1 if z[a[1]] in 'νςρλ' or k>2 and z[a[1]] in 'μγσ' else a[1]); cuts.append(c)
        o=[];q=0;W=(g[1]-g[0])/len(s)
        for c in cuts+[len(s)]: o.append([g[0]+q*W,g[0]+c*W,s[q:c]]); q=c
        return o
    N=[g for g in A if g['tok']!='V' and g['tok'][:2]!='M=']
    def dp(G):
        n,m=len(N),len(G); INF=1e9; F=np.full((m+1,n+1),INF); B=np.zeros((m+1,n+1),int); F[0,:]=np.arange(n+1)*22
        for i in range(1,m+1):
            gx=(G[i-1][0]+G[i-1][1])/2
            for j in range(1,n+1):
                nx=(N[j-1]['b'].x+N[j-1]['b'].x1)/2; a=F[i-1,j-1]+min(abs(gx-nx),130); b=F[i,j-1]+22
                F[i,j],B[i,j]=(a,1) if a<=b else (b,0)
        if F[m,n]>=INF: return INF,None
        o=['-']*n;i,j=m,n
        while i>0:
            if B[i,j]: o[j-1]=G[i-1][2]; i-=1
            j-=1
        return F[m,n],o
    G2=[q for g in G for q in split(g)]
    while len(G2)>len(N) and len(G2)>1:
        k=min(range(len(G2)-1),key=lambda k:G2[k+1][0]-G2[k][1]); G2[k][1]=G2[k+1][1]; G2[k][2]+='_'+G2.pop(k+1)[2]
    return dp(G2)[1] or []
if __name__=='__main__':
    import difflib,glob
    if len(sys.argv)>1 and sys.argv[1]=='test':
        t=e=0
        for p in range(196,217):
            g=[l[1:].split() for l in open(f't/{p}.txt',encoding='utf8') if l[0]=='>']; P=[x for x in page(p) if len(x[1])>1]
            for n,(a,(r,A)) in enumerate(zip(g,P)):
                q=lyrics(p,r,A); a=[z.split('^')[-1] for z in a]; bad=sum(max(j-i,l-k) for o,i,j,k,l in difflib.SequenceMatcher(None,a,q,autojunk=False).get_opcodes() if o!='equal'); t+=len(a); e+=bad
                if n in(3,8): print(p,n+1,'\n ',' '.join(a),'\n ',' '.join(q))
        print(t,e)
