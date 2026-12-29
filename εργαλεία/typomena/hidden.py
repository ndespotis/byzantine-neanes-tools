# hidden.py YYMMDD [--fix] : invisible text (render mode 3) in the PDF; --fix drops it from items.json
import sys,json,pymupdf as f
k=sys.argv[1]; d=f.open(open(f'w{k}/pdfpath.txt',encoding='utf8').read().strip()); H={}
for i in range(len(d)):
    for s in d[i].get_texttrace():
        if s.get('type')==3 or s.get('opacity',1)==0:
            for c in s['chars']: H.setdefault(i+1,[]).append((c[2][0],c[2][1],round(s['size'],1)))
I=json.load(open(f'w{k}/items.json',encoding='utf8')); keep=[]; out=[]
for o in I:
    b=o['bbox']; h=any(abs(x-b[0])<1.2 and b[1]-2<=y<=b[3]+2 and abs(z-o['size'])<.3 for x,y,z in H.get(o['page'],[]))
    (out if h else keep).append(o)
t={}
for o in out: t.setdefault((o['page'],round(o['bbox'][1]),o['size']),[]).append(o['c'])
print(k,{a:''.join(c)[:40] for a,c in t.items()})
if '--fix' in sys.argv: json.dump(keep,open(f'w{k}/items.json','w'),ensure_ascii=False)
