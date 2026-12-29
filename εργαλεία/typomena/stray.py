# stray.py ID... : headings without music, tempo sign set twice, first elements without a heading
import json,glob,sys
for k in sys.argv[1:]:
    for f in sorted(glob.glob(f'out{k}/*.byzx')):
        E=json.load(open(f,encoding='utf8'))['staff']['elements']
        for i,e in enumerate(E):
            if e['elementType']=='ModeKey' and (E[i+1]['elementType'] in('ModeKey','Empty') or i==0 and E[1]['elementType']=='TextBox'): print('STRAY',f,i)
            if e['elementType']=='ModeKey' and e.get('tempo') and any(x['elementType']=='Tempo' for x in E[i+1:i+4]): print('TEMPO twice',f,i)
