#!/usr/bin/env python3
"""Visual checks.
  inspect_glyphs.py unknown CONFIG.json OUT.png          contact sheet of glyph shapes not in glyphs.json (shows hash prefix + count)
  inspect_glyphs.py region  CONFIG.json PAGE X0 Y0 X1 Y1 OUT.png   crop of the PDF with glyph names (g12 ...) over every glyph
Show the PNG to the user (or Read it) to identify new signs / debug a martyria mismatch."""
import sys, json, io, pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
mode, cfg = sys.argv[1], json.load(open(sys.argv[2])); W = cfg['work'].rstrip('/')+'/'
G = json.load(open(cfg.get('glyphs', HERE+'/glyphs.json'))); imgs = json.load(open(W+'imgs.json')); doc = fitz.open(cfg['pdf'])
try: F = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 14)
except Exception: F = ImageFont.load_default()
if mode == 'unknown':
    from collections import Counter
    cnt = Counter(o['id'] for o in imgs if o['id'] not in G); first = {}
    for o in imgs:
        if o['id'] in cnt and o['id'] not in first: first[o['id']] = o
    tiles = []
    for h, n in cnt.most_common():
        o = first[h]; r = fitz.Rect(o['x0']-25, o['y0']-15, o['x1']+25, o['y1']+5)
        im = Image.open(io.BytesIO(doc[o['page']-1].get_pixmap(matrix=fitz.Matrix(5, 5), clip=r).tobytes('png'))).convert('RGB')
        d = ImageDraw.Draw(im); Z = 5
        d.rectangle([(o['x0']-r.x0)*Z, (o['y0']-r.y0)*Z, (o['x1']-r.x0)*Z, (o['y1']-r.y0)*Z], outline=(255, 0, 0), width=2)
        d.text((3, 3), f'{h[:8]} n={n} p{o["page"]}', fill=(0, 0, 255), font=F); im.thumbnail((360, 260)); tiles.append(im)
    if not tiles: print('no unknown glyphs'); sys.exit()
    C = 4; sh = Image.new('RGB', (C*360, ((len(tiles)+C-1)//C)*260), 'white')
    for i, t in enumerate(tiles): sh.paste(t, ((i % C)*360, (i//C)*260))
    sh.save(sys.argv[3]); print(len(tiles), 'unknown shapes ->', sys.argv[3])
else:
    P, x0, y0, x1, y1, out = int(sys.argv[3]), *map(float, sys.argv[4:8]), sys.argv[8]
    r = fitz.Rect(x0, y0, x1, y1); Z = 6
    im = Image.open(io.BytesIO(doc[P-1].get_pixmap(matrix=fitz.Matrix(Z, Z), clip=r).tobytes('png'))).convert('RGB'); d = ImageDraw.Draw(im)
    for o in imgs:
        if o['page'] == P and o['x1'] > x0 and o['x0'] < x1 and o['y1'] > y0 and o['y0'] < y1:
            g = G.get(o['id']); lab = g['n'] if g else '?'+o['id'][:6]
            d.rectangle([(o['x0']-x0)*Z, (o['y0']-y0)*Z, (o['x1']-x0)*Z, (o['y1']-y0)*Z], outline=(0, 160, 0) if g else (255, 0, 0))
            d.text(((o['x0']-x0)*Z+2, (o['y0']-y0)*Z-14), lab, fill=(200, 0, 0), font=F)
    im.save(out); print('->', out)
