# conv.py YYMMDD [NN ...] : convert the outputs of a booklet (4 processes, long ones first) and in the SAME pass collect
# what octave.py, roots.py and par.py each used to reconvert for: par.log, oct.log, mart.json
import sys,re,json,io,os,contextlib,collections,traceback,functools
sys.path.insert(0,'.')
from multiprocessing import Pool
K=sys.argv[1]; W='w'+K; ONLY=sys.argv[2:]
def one(k):
    import convert as C, stanitsas as S
    P=json.load(open(W+'/plan.json',encoding='utf8')); P['outputs']=[P['outputs'][k]]
    f=f'{W}/tmp_{k}.json'; json.dump(P,open(f,'w',encoding='utf8'),ensure_ascii=False); C.log.clear(); b=io.StringIO(); R=[]; M=[]; F=[]; old=C.check
    def check(A):
        bb=io.StringIO()
        with contextlib.redirect_stdout(bb): r=old(A)
        for l in bb.getvalue().splitlines():
            m=re.search(r'S(\d+) el(\d+) page (\d+) y(\d+): computed (\w+), book (\w+)',l)
            if m:
                nx=A[int(m[1])][int(m[2])+1:int(m[2])+2]; pv=A[int(m[1])][int(m[2])]
                print(l+('  [END' if not nx else '  [CAP' if nx[0]['elementType']=='DropCap' or 'Box' in nx[0]['elementType'] else '  [CAP' if int(m[2]) and 'Box' in A[int(m[1])][int(m[2])-1]['elementType'] else '  [mid')+(' tick' if 'g66' in (pv.get('_mg') or ()) else '')+']')
            else: print(l)
        N=C.NAMES; p=None; by=collections.defaultdict(list)
        for c in C.comps:
            if c['g'].get('mart'): by[c['page']].append(c)
        pos={id(e):i for b in A.values() for i,e in enumerate(b)}
        for si,s in enumerate(C.SECT):
            if s.get('startNote'): p=C.apos(s['startNote'].replace('Low','') if s['startNote'] in('ZoLow',) else s['startNote'])
            for e in A[si]:
                if e['elementType']=='Martyria': M.append((e.get('_mg'),e.get('_ln'),round(e.get('_x',0))))
                if '_start' in e: p=C.apos(e['_start'])
                elif e['elementType']=='Note': p+=sum(C.STEPS[e['quantitativeNeume']])
                elif e['elementType']=='Martyria':
                    if e.get('auto') is False: p=C.apos(e['note'])
                    ls=[c for c in by[e['_ln'][0]] if abs(c['x0']-e['_x'])<22 and -62<c['cy']-e['_ln'][1]<24]
                    L=[c for c in ls if c['k'] in('g19','g24','g36','g41','g61','g64','g68','g55')]
                    R0=[c for c in ls if c not in L and c['k']!='g66' and L and min(abs(c['cy']-d['cy']) for d in L)<16]; L=[c for c in L if R0 and min(abs(c['cy']-d['cy']) for d in R0)<16]
                    low=bool(L and R0 and all(any(0<l['y0']-c['y0']-4 and l['y0']-c['y0']<16 for c in R0) for l in L))
                    nx=A[si][A[si].index(e)+1:][:1] if 0 else A[si][pos[id(e)]+1:][:1]; tk='g66' in (e['_mg'] or ()); nm=N[p%7]
                    bk=C.apos(nm+('High' if tk else 'Low' if low and nm!='Zo' else ''))
                    end=not nx or nx[0]['elementType']=='DropCap' or 'Box' in nx[0]['elementType'] or (pos[id(e)]>0 and 'Box' in A[si][pos[id(e)]-1]['elementType'])
                    if bk!=p and end and e.get('auto') is not False: F.append([*e['_ln'],nm+('High' if tk else ''),'Diatonic'])
                    R.append((e['_ln'],e['_mg'],p//7,'g66' in (e['_mg'] or ()),low,N[p%7],'END' if end else 'mid'))
                    if bk!=p and end: p=bk
        return r
    C.check=check
    try:
        with contextlib.redirect_stdout(b): S.main(f)
    except Exception: b.write(traceback.format_exc())
    C.check=old; os.remove(f)
    return k,b.getvalue(),collections.Counter(map(str,[l for l in C.log if l[0]!='split'])),R,M,F
if __name__=='__main__':
    O=json.load(open(W+'/plan.json',encoding='utf8'))['outputs']; ks=[k for k in range(len(O)) if not ONLY or O[k]['file'][:2] in ONLY]
    ks.sort(key=lambda k:O[k]['start'][0]-O[k]['end'][0]); D={}
    with Pool(4) as p:
        for r in p.imap_unordered(one,ks,chunksize=1): D[r[0]]=r
    L=[]; T=collections.Counter(); Q=[]; FF=[]; mf=W+'/mart.json'; J=json.load(open(mf,encoding='utf8')) if ONLY and os.path.exists(mf) else {}
    for k in sorted(D):
        _,t,u,R,M,F=D[k]; FF+=F; L+=[t.split('\nREPORT')[0].strip(),' '.join(l for l in t.split('mismatches)')[-1].splitlines() if l.strip())]+[f'   LOG {a} {v}' for a,v in u.items()]
        J[O[k]['file']]=M
        for r in R:
            T[(r[2],r[5],r[3],r[4])]+=1; hi=r[2]>=(1 if r[5]=='Zo' else 2); lo=r[2]<=(-1 if r[5]=='Zo' else 0)
            if hi!=r[3] or lo!=r[4]: Q.append(' '.join(map(str,(O[k]['file'][:12],)+tuple(r))))
    open(W+'/par.log','w',encoding='utf8').write('\n'.join(L)); json.dump(J,open(mf,'w',encoding='utf8'),ensure_ascii=False)
    open(W+'/oct.log','w',encoding='utf8').write('\n'.join(Q+[str(sorted(T.items()))]))
    print(*[l for l in '\n'.join(L).splitlines() if any(w in l for w in('computed','unknown','octave','Error','LOG'))],sep='\n'); print('--- octave'); print(*Q,sep='\n')
    json.dump(FF,open(W+'/force.json','w'))
    print('octave restarts at verse ends:',FF)
