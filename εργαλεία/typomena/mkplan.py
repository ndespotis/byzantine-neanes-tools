# mkplan.run('210117', B, O): plan.json of a booklet from its modes_guess.json, overrides B {(page,y):template} and outputs O
import json,os,sys
def run(k,B,O,lyrfix={},**kw):
    W='w'+k; G=json.load(open(W+'/modes_guess.json')); D={(p,y):v for p,y,v in G}
    for a in B: D[a]=B[a]
    m=[[p,y,v or 200] for (p,y),v in sorted(D.items())]
    P=dict(pdf=open(W+'/pdfpath.txt',encoding='utf8').read().strip(),work=W,template='protypo.byzx',outdir='out'+k,modes=m,
     outputs=[dict(file=f+'.byzx',start=[a,b],end=[c,d],**(dict(skip=x[0]) if x else {})) for f,a,b,c,d,*x in O],
     pageSetup=dict(neumeDefaultSpacing=1.5,lyricsMinimumSpacing=3,leftMargin=72,rightMargin=72,dropCapDefaultFontSize=60),
     glyphs=W+'/glyphs.json',manualMartyria=[],textLines=[],marks=[],startMarks=[],lyrfix=lyrfix)
    P.update(kw)
    for f in('manualMartyria','textLines','marks','startMarks','lyrfix','octaveMartyria','filePageSetup','alternateLines'):
        if os.path.exists(f'{W}/{f}.json'): P[f]=json.load(open(f'{W}/{f}.json',encoding='utf8'))
    json.dump(P,open(W+'/plan.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    # every page of the booklet from 14 on is in an output, or is listed here
    inn=set()
    for f,a,b,c,d,*x in O: inn|=set(range(a,c+1))
    import pymupdf; n=pymupdf.open(P['pdf']).page_count
    print(len(m),'modes; default 200 used at',[q for q,v in D.items() if not v],'; pages outside:',[p for p in range(1,n+1) if p not in inn])
