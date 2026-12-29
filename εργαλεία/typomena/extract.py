#!/usr/bin/env python3
"""Extract neume glyph placements + text from a Byzantine-chant PDF.
usage: extract.py PDF FIRST_PAGE LAST_PAGE OUTDIR   (1-based pages, inclusive)
writes OUTDIR/imgs.json  [{page,id,x0,x1,y0,y1}]  id = shape hash (md5 of 1-bit pixels+size)
       OUTDIR/items.json [{page,kind:'txt',font,size,c,bbox}]"""
import sys, json, zlib, hashlib, pikepdf, pymupdf as fitz
from PIL import Image
pdfp, P0, P1, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
FP = {}
def shash(pil):
    pil = pil.convert('1')
    h = hashlib.md5(pil.tobytes() + bytes(str(pil.size), 'ascii')).hexdigest()
    if h not in FP:          # size-independent fingerprint of the ink, for matching scaled variants
        g = pil.convert('L')
        if sum(1 for v in g.getdata() if v < 128)*2 > g.size[0]*g.size[1]: g = Image.eval(g, lambda v: 255-v)   # ink = minority colour
        bb = Image.eval(g, lambda v: 255-v).getbbox()
        if bb:
            c = g.crop(bb); t = c.resize((24, 24), Image.BOX)
            FP[h] = dict(w=bb[2]-bb[0], h=bb[3]-bb[1], bits=''.join('1' if v < 215 else '0' for v in t.getdata()))
    return h
def mul(a, b):
    return [a[0]*b[0]+a[1]*b[2], a[0]*b[1]+a[1]*b[3], a[2]*b[0]+a[3]*b[2], a[2]*b[1]+a[3]*b[3], a[4]*b[0]+a[5]*b[2]+b[4], a[4]*b[1]+a[5]*b[3]+b[5]]
def ccitt_pil(raw, W, H):
    """2021 booklets (Ghostscript): inline images are CCITT G4; wrap the data in a TIFF so libtiff decodes it (black = 0, as in the PDF)."""
    import struct, io
    tags = [(256, 4, 1, W), (257, 4, 1, H), (258, 3, 1, 1), (259, 3, 1, 4), (262, 3, 1, 0), (273, 4, 1, 122), (277, 3, 1, 1), (278, 4, 1, H), (279, 4, 1, len(raw))]
    ifd = struct.pack('<H', len(tags)) + b''.join(struct.pack('<HHL', t, k, n) + (struct.pack('<L', v) if k == 4 else struct.pack('<HH', v, 0)) for t, k, n, v in tags) + struct.pack('<L', 0)
    return Image.open(io.BytesIO(b'II*\x00' + struct.pack('<L', 8) + ifd + raw)).convert('1')
def true_pil(ii):
    """Correct decode of a 1-bit inline image (PNG predictor rows = DecodeParms Columns bytes)."""
    raw = ii.read_raw_bytes(); W, Hh = ii.width, ii.height; rl = (W+7)//8; need = rl*Hh
    if 'CCITTFax' in str(ii.obj.get('/Filter', ii.obj.get('/F'))) or str(ii.obj.get('/Filter', ii.obj.get('/F'))) == '/CCF': return ccitt_pil(raw, W, Hh)
    try: data = zlib.decompress(raw)
    except Exception:
        return Image.frombytes('1', (W, Hh), raw[:need] + bytes(max(0, need-len(raw))))
    dp = ii.obj.get('/DecodeParms', ii.obj.get('/DP'))
    pred = int(dp.get('/Predictor', 1)) if dp is not None else 1
    if pred >= 10:
        cols = int(dp.get('/Columns', 1)); bpc = int(dp.get('/BitsPerComponent', 8)); colors = int(dp.get('/Colors', 1))
        row = (cols*bpc*colors+7)//8; bpp = max(1, bpc*colors//8); out = bytearray(); prev = bytearray(row); i = 0
        while i < len(data):
            ft = data[i]; line = bytearray(data[i+1:i+1+row]); i += 1+row
            for j in range(len(line)):
                a = line[j-bpp] if j >= bpp else 0; b = prev[j] if j < len(prev) else 0; c = prev[j-bpp] if j >= bpp else 0
                if ft == 1: line[j] = (line[j]+a) & 255
                elif ft == 2: line[j] = (line[j]+b) & 255
                elif ft == 3: line[j] = (line[j]+((a+b) >> 1)) & 255
                elif ft == 4:
                    p = a+b-c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                    line[j] = (line[j]+(a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
            out += line; prev = line
        data = bytes(out)
    return Image.frombytes('1', (W, Hh), data[:need] + bytes(max(0, need-len(data))))
def inline_pil(ii):
    raw = ii.read_raw_bytes()
    try: raw = zlib.decompress(raw)
    except Exception:
        try: return ii.as_pil_image()
        except Exception:
            rl = (ii.width+7)//8; need = rl*ii.height   # uncompressed 1-bit inline image
            raw = raw[:need] + b'\x00'*max(0, need-len(raw))
            return Image.frombytes('1', (ii.width, ii.height), raw)
    W = ii.width; rl = (W+7)//8; rows = []; prev = bytearray(rl); i = 0
    while i < len(raw):          # PNG predictor
        ft = raw[i]; line = bytearray(raw[i+1:i+1+rl]); i += 1+rl
        for j in range(len(line)):
            a = line[j-1] if j else 0; b = prev[j]; c = prev[j-1] if j else 0
            if ft == 1: line[j] = (line[j]+a) & 255
            elif ft == 2: line[j] = (line[j]+b) & 255
            elif ft == 3: line[j] = (line[j]+((a+b) >> 1)) & 255
            elif ft == 4:
                p = a+b-c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                line[j] = (line[j]+(a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        rows.append(bytes(line)); prev = line
    raw = b''.join(rows); need = rl*ii.height
    if len(raw) < need: raw += b'\x00'*(need-len(raw))
    return Image.frombytes('1', (ii.width, ii.height), raw[:need])
import os
AP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glyph_alias.json')
ALIAS = json.load(open(AP)) if os.path.exists(AP) else {}; LATE = []
def zlib_ok(ii):
    try: zlib.decompress(ii.read_raw_bytes()); return True
    except Exception: return False
pdf = pikepdf.open(pdfp); out = []; xcache = {}; ICACHE = {}
for pn in range(P0-1, P1):
    page = pdf.pages[pn]; H = float(page.mediabox[3]); ctm = [1,0,0,1,0,0]; st = []
    for ops, op in pikepdf.parse_content_stream(page):
        o = str(op); pil = None; h = None
        if o == 'q': st.append(ctm[:]); continue
        if o == 'Q': ctm = st.pop(); continue
        if o == 'cm': ctm = mul([float(x) for x in ops], ctm); continue
        if o == 'Do':
            xo = page.Resources.XObject[str(ops[0])]
            if xo.get('/Subtype') != '/Image': continue
            key = xo.objgen
            if key not in xcache: xcache[key] = shash(pikepdf.PdfImage(xo).as_pil_image())
            h = xcache[key]
        elif o == 'INLINE IMAGE':
            ck = (bytes(ops[0].read_raw_bytes()), ops[0].width, ops[0].height, str(ops[0].obj.get('/DecodeParms', ops[0].obj.get('/DP'))), str(ops[0].obj.get('/Filter', ops[0].obj.get('/F'))))   # 2021-01-17: each distinct image is decoded once
            if ck not in ICACHE:
                th = 't'+shash(true_pil(ops[0]))       # canonical hash of the real bitmap
                try: lh = shash(inline_pil(ops[0]))     # legacy hash (what glyphs.json is keyed by)
                except Exception: lh = None
                ok = bool(lh and zlib_ok(ops[0]))
                if ok: ALIAS.setdefault(th, lh)
                ICACHE[ck] = (th, lh, ok)
            th, lh, ok = ICACHE[ck]
            h = lh if ok else ALIAS.get(th, th)
            if h == th: LATE.append(len(out))      # resolve after the whole PDF was read
        else: continue
        x0, y0, x1, y1 = ctm[4], ctm[5], ctm[0]+ctm[4], ctm[3]+ctm[5]
        out.append(dict(page=pn+1, id=h, x0=min(x0,x1), x1=max(x0,x1), y0=H-max(y0,y1), y1=H-min(y0,y1)))
for k in LATE: out[k]['id'] = ALIAS.get(out[k]['id'], out[k]['id'])
json.dump(ALIAS, open(os.environ.get('ALIAS_OUT', AP), 'w'))
json.dump(out, open(OUT+'/imgs.json', 'w')); json.dump(FP, open(OUT+'/shapes.json', 'w'))
d = fitz.open(pdfp); items = []
for pn in range(P0-1, P1):
    for b in d[pn].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for ch in s['chars']:
                    items.append(dict(page=pn+1, kind='txt', font=s['font'], size=round(s['size'],1), c=ch['c'], bbox=ch['bbox']))
json.dump(items, open(OUT+'/items.json', 'w'), ensure_ascii=False)
print('placements', len(out), 'distinct glyphs', len({o['id'] for o in out}), 'text chars', len(items))
