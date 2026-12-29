# automart.py YYMMDD : mismatches at the end of a verse (next comes a drop cap or the section ends) become manual martyriae: the book shows the next start there
import sys,re,json,os
f=f'w{sys.argv[1]}/manualMartyria.json'; M=json.load(open(f)) if os.path.exists(f) else []; n=0
for l in open(f'w{sys.argv[1]}/par.log',encoding='utf8'):
    m=re.search(r'page (\d+) y(\d+): computed (\w+), book (\w+)  \[(END|CAP)',l)
    if m and [int(m[1]),int(m[2])] not in M: M.append([int(m[1]),int(m[2])]); n+=1; print(l.strip())
json.dump(sorted(M),open(f,'w')); print(n,'added')
# octave: a verse ends an octave away from what the book prints there = the next verse starts from the printed note
g=f'w{sys.argv[1]}/octaveMartyria.json'; O=json.load(open(g)) if os.path.exists(g) else []; F=json.load(open(f'w{sys.argv[1]}/force.json')); k=0
for x in ([] if n else F):      # first the notes, then (next round) the octaves
    if x[:2] not in [o[:2] for o in O]: O.append(x); k+=1
json.dump(O,open(g,'w')); print(k,'octave added',F if k else ''); sys.exit(0 if n+k else 3)
