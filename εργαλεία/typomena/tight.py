# tight.py ID : files with lines that Neanes wraps (wID/wraps.out) get closer spacing in filePageSetup.json; prints what still wraps at the closest step
import sys,json,re,os
K=sys.argv[1]; f=f'w{K}/filePageSetup.json'; F=json.load(open(f)) if os.path.exists(f) else {}
S=[dict(neumeDefaultSpacing=.9,lyricsMinimumSpacing=2,leftMargin=66,rightMargin=66),dict(neumeDefaultSpacing=.5,lyricsMinimumSpacing=1.5,leftMargin=62,rightMargin=62)]
N=sorted({l[:2] for l in open(f'w{K}/wraps.out',encoding='utf8') if re.match(r'\d\d ',l)}); ch=0
for n in N:
    i=S.index(F[n])+1 if F.get(n) in S else 0
    if i<len(S): F[n]=S[i]; ch+=1
json.dump(F,open(f,'w')); print('tightened',N if ch else '-',ch); sys.exit(0 if ch else 3)
