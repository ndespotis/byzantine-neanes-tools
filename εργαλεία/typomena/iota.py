# iota.py YYMMDD : every iota subscript in the output, in its context, to check lyrfix.json
import json,glob,re,sys
k=sys.argv[1]; out={}
for f in sorted(glob.glob(f'out{k}/*.byzx')):
    L=[('·'+e.get('content','')) if e['elementType']=='DropCap' else e.get('lyrics') or '' for e in json.load(open(f,encoding='utf8'))['staff']['elements'] if e['elementType'] in('Note','DropCap')]
    L=[x for x in L if x]; last=-9
    for i,l in enumerate(L):
        if re.search('[ῳῃᾳ]',l) and i-last>5: out[''.join(L[max(0,i-4):i])+'['+''.join(L[i:i+3])+']']=1; last=i
print(' | '.join(out))
