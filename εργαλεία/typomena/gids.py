# glyph ids that the text decoder does not know: gids.py PDF [pages all]
import sys,collections,pymupdf as f,textdecode as T
from multiprocessing import Pool
def one(a):
    pdf,lo,hi=a; d=f.open(pdf); C={}
    for p in range(lo,min(hi,d.page_count)):
        for sp in d[p].get_texttrace():
            if 'BKLogosPol' not in sp['font']: continue
            b='Bold' in sp['font']; M={**{k:v for k,v in T.REG.items() if k>=160},**T.BOLD} if b else T.REG
            cs=sp['chars']
            for i,c in enumerate(cs):
                if c[1] in M or (not b and c[1] in T.BREATH): continue
                u=chr(c[0])
                if u.isspace() or u in '.,:;()-–[]!…*0123456789' or ('α'<=u<='ώ') or ('Α'<=u<='Ω'): continue
                if round(sp['size'])<=21 and not (sp['color'][0]>.5): continue
                C.setdefault((b,c[1],u),[]).append((p+1,round(c[3][3]),''.join(x[0] for x in T.decode_span(dict(sp,chars=cs[max(0,i-6):i+8])))))
    return C
if __name__=='__main__':
    n=f.open(sys.argv[1]).page_count; R={}
    with Pool(4) as p:
        for C in p.map(one,[(sys.argv[1],k,k+20) for k in range(0,n,20)]):
            for k,v in C.items(): R.setdefault(k,[]).extend(v)
    for k,v in sorted(R.items()): print(k,len(v),v[:3])
