import sys; sys.path.insert(0,'.'); W='w'+sys.argv[1]; OUT='out'+sys.argv[1]      # ID of the booklet
# sign conservation: book glyphs per page vs signs in the output, by kind
import json,glob,collections as K
G=json.load(open(W+'/glyphs.json',encoding='utf8'));I=json.load(open(W+'/imgs.json'));P=json.load(open(W+'/plan.json',encoding='utf8'))
heads={(p,y) for p,y,_ in P['modes']}; book=K.defaultdict(K.Counter); out=K.defaultdict(K.Counter)
kind={'FLAT':'acc','FLAT4':'acc','FLAT6':'acc','SHARP':'acc','SHARP4':'acc','V':'vareia','KL':'klasma','KOR':'koronis','PSI':'psif','ANT':'antik','HET':'het','HOM':'homal','YFEN':'yfen','YFENB':'yfen','TEMPO':'tempo','BAR':'bar','G':'gorgon','DG':'gorgon','TG':'gorgon','ARG':'gorgon','HEMI':'gorgon','VD':'vdot','X':'cross','BR':'breath'}
def inside(p,y): return any(tuple(o['start'])<(p,y+20)<tuple(o['end']) for o in P['outputs'])
for o in I:
    g=G[o['id']]
    if not inside(o['page'],o['y0']): continue
    if any(p==o['page'] and y-45<o['y0']+(o['y1']-o['y0'])*.17<y+12 for p,y in heads): continue
    k='fth' if 'fthora' in g else kind.get(g.get('role')) or (g['n'] if g.get('skip') else None)
    if k: book[o['page']][k]+=1
import os
for f in glob.glob(OUT+'/*.byzx'):
    if not os.path.exists(W+'/lines/'+os.path.basename(f)+'.json'): continue
    E=json.load(open(f,encoding='utf8'))['staff']['elements']
    for k,p,y in json.load(open(W+'/lines/'+os.path.basename(f)+'.json')):
        e=E[k];c=out[p]
        for a,n in(('fthora','fth'),('secondaryFthora','fth'),('accidental','acc'),('secondaryAccidental','acc'),('tertiaryAccidental','acc'),('vareia','vareia'),('koronis','koronis'),('tie','yfen'),('tempo','tempo'),('measureBarLeft','bar'),('measureBarRight','bar'),('gorgonNeume','gorgon'),('secondaryGorgonNeume','gorgon')):
            if e.get(a): c[n]+=1
        t=e.get('timeNeume','');c['klasma']+=t.startswith('Klasma')
        v=e.get('vocalExpressionNeume','');n={'Psifiston':'psif','Antikenoma':'antik','HeteronConnecting':'het','HomalonConnecting':'homal','Homalon':'homal'}.get(v)
        if n:c[n]+=1
        q=e.get('quantitativeNeume');c['vdot']+=q=='VareiaDotted';c['cross']+=q=='Cross' or bool(e.get('stavros'));c['breath']+=q=='Breath';c['tempo']+=e['elementType']=='Tempo'
tot=K.Counter()
for p in sorted(book):
    d={k:(book[p][k],out[p][k]) for k in set(book[p])|set(out[p]) if book[p][k]!=out[p][k]}
    for k,(a,b) in d.items(): tot[k]+=a-b
    if d: print(p,d)
print('lost(+)/extra(-):',dict(tot)); s=K.Counter()
for p in book: s+=book[p]
print(dict(s))
