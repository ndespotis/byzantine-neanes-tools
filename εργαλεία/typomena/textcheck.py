# every non-lyric text line of the PDF must be in some output. usage: textcheck.py PLAN
import sys,json,glob,re,html,unicodedata,pymupdf as f
sys.path.insert(0,'.')
import stanitsas as S
P=json.load(open(sys.argv[1],encoding='utf8')); d=f.open(P['pdf'])
S.TEXTLINES.update(map(tuple,P.get('textLines',[])))
n=lambda t:''.join(c for c in unicodedata.normalize('NFC',html.unescape(re.sub('<[^>]+>','',t))) if c.isalnum())
miss=0
for o in P['outputs']:
    if 'Εξώφυλλο' in o['file']: continue
    raw=json.load(open(P['outdir'].rstrip('/')+'/'+o['file'],encoding='utf8'))['staff']['elements']
    T=n(''.join(e.get('content','') or '' for e in raw if 'Box' in e['elementType'])+''.join(a['text'] for e in raw for a in e.get('annotations',[])))
    for pn,l,k in S.classify(d,tuple(o['start']),tuple(o['end'])):
        if k in('lyric','mode'): continue
        t=n(S.ltext(l))
        if t and t not in T: miss+=1; print(o['file'],pn,l['y'],k,S.ltext(l)[:90])
print('missing lines',miss)
