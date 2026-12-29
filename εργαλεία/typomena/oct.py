# oct.py ID page,y,Note,Scale ... [-page,y ...] : set octaveMartyria entries by hand; -page,y removes that point from manual and octave lists
import sys,json,os
K=sys.argv[1]; f=f'w{K}/octaveMartyria.json'; g=f'w{K}/manualMartyria.json'
O=json.load(open(f)) if os.path.exists(f) else []; M=json.load(open(g)) if os.path.exists(g) else []
for a in sys.argv[2:]:
    p=a.lstrip('-').split(','); k=[int(p[0]),int(p[1])]; O=[o for o in O if o[:2]!=k]
    if a[0]=='-': M=[m for m in M if m!=k]
    else: O.append(k+p[2:])
json.dump(O,open(f,'w')); json.dump(M,open(g,'w')); print(O)
