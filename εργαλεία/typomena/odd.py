import sys; sys.path.insert(0,'.'); W='w'+sys.argv[1]; OUT='out'+sys.argv[1]      # ID of the booklet
import json,glob,re,html,os
ok=re.compile(r'[Ͱ-Ͽἀ-῿0-9 .,;·:()«»…\-–\'’!\n\xa0*\[\]]')
from collections import Counter
low=Counter()
for f in sorted(glob.glob(OUT+'/*.byzx')):
    raw=open(f,encoding='utf8').read()
    if '"_' in raw: print('PRIV',f,set(re.findall(r'"(_\w+)"',raw)))
    for i,e in enumerate(json.loads(raw)['staff']['elements']):
        if e['elementType']=='Martyria' and not e['auto'] and 'Thi' in e['note']: low[os.path.basename(f)[:6],e['note']]+=1
        t=html.unescape(re.sub('<[^>]+>','',e.get('content','')))+(e.get('lyrics') or '')
        if not all(ok.match(x) or x in'𝂵𝂴' for x in t): print('ODD',f,t[:90])
        if re.search('δ’ |Οἰκτίρμον σ',t): print(os.path.basename(f)[:2],t[:110])
print(low)
