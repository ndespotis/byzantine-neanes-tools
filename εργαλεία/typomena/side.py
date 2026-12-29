# side.py YYMMDD OUT NN:BOOKPAGE ... : render page beside its book page, for each
import sys,glob,pymupdf as f
from PIL import Image
from find import where
K=sys.argv[1]; src=f.open(open(f'w{K}/pdfpath.txt',encoding='utf8').read().strip()); H=1000; ims=[]
for s in sys.argv[3:]:
    a,p=s.split(':'); p=int(p); d=f.open(glob.glob(f'w{K}/r/{a}*.pdf')[0])
    for q in(d[where(K,a,p)-1],src[p-1]):
        z=H/q.rect.height; x=q.get_pixmap(matrix=f.Matrix(z,z)); ims.append(Image.frombytes('RGB',(x.width,x.height),x.samples))
o=Image.new('RGB',(sum(i.width for i in ims),H)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(sys.argv[2])
