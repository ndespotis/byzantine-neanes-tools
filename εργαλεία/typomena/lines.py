import sys; sys.path.insert(0,'.'); W='w'+sys.argv[1]; OUT='out'+sys.argv[1]      # ID of the booklet
import sys,io,pymupdf as f
from PIL import Image,ImageDraw
d=f.open(open(W+'/pdfpath.txt',encoding='utf8').read().strip())
T=[]
for s in sys.argv[3].split(','):
    p,a,b=map(int,s.split(':')); im=Image.open(io.BytesIO(d[p-1].get_pixmap(matrix=f.Matrix(1.5,1.5),clip=f.Rect(45,a,550,b)).tobytes('png'))).convert('RGB'); ImageDraw.Draw(im).text((3,3),s,fill=(0,0,255)); T.append(im)
S=Image.new('RGB',(max(t.width for t in T),sum(t.height+5 for t in T)),'red');y=0
for t in T:S.paste(t,(0,y));y+=t.height+5
S.save(sys.argv[2])
