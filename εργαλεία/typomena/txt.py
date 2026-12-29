import sys; sys.path.insert(0,'.'); W='w'+sys.argv[1]; OUT='out'+sys.argv[1]      # ID of the booklet
import sys; sys.path.insert(0,'.')
import pymupdf as f,glob,stanitsas as S
d=f.open(open(W+'/pdfpath.txt',encoding='utf8').read().strip())
for p,l,k in S.classify(d,(1,0),(d.page_count,900)):
    if k!='lyric': print(p,round(l['y']),round(l['x0']),l['size'],k,'R' if all(s['red'] for s in l['segs']) else '-',S.ltext(l)[:60])
