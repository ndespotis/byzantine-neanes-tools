# find.py YYMMDD NN BOOKPAGE : page of the render that holds a book page (by its lyrics)
import sys,json,glob,re,pymupdf as f
def where(K,nn,pg):
    b=glob.glob(f'out{K}/{nn}*.byzx')[0].replace('\\','/'); n=b.split('/')[-1]; E=json.load(open(b,encoding='utf8'))['staff']['elements']; z=lambda t:re.sub('[^α-ωΑ-Ω]','',t.replace('ς','σ'))
    by={}
    for k,p,y in json.load(open(f'w{K}/lines/{n}.json')):
        if p==pg: by.setdefault(y,[]).append(E[k].get('lyrics') or '')
    want=[z(''.join(v)) for _,v in sorted(by.items())]; d=f.open(f'w{K}/r/{n[:-5]}.pdf'); S=[]
    for p in d:
        t=z(''.join(w[4] for w in p.get_text('words'))); S.append(sum(len(w)>4 and w in t for w in want))
    return S.index(max(S))+1
if __name__=='__main__': print(where(sys.argv[1],sys.argv[2],int(sys.argv[3])))
