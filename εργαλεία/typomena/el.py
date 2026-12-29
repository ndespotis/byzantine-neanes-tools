# el.py YYMMDD 'NN' PAGE Y0 Y1 : converted elements of a file in a page range
import json,sys,glob,os
k,nn,p,a,b=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6])
f=glob.glob(f'out{k}/{nn} *.byzx')[0]; E=json.load(open(f,encoding='utf8'))['staff']['elements']; L=json.load(open(f'w{k}/lines/{os.path.basename(f)}.json'))
y0=None
for i,q,y in L:
    if q==p and a<=y<=b:
        e=E[i]
        if y!=y0: print(f'\n[{q},{y}]',end=' '); y0=y
        print({'Martyria':'M:'+str(e.get('note'))+('' if e.get('auto') else '!')}.get(e['elementType'],e.get('quantitativeNeume',e['elementType'])),e.get('lyrics',''),*[e[x] for x in('gorgonNeume','fthora','secondaryFthora','accidental') if e.get(x)],end=' | ')
print()
