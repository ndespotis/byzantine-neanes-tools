#!/usr/bin/env python3
"""Cover page (PDF page 1) -> one RichTextBox like a hand-made cover file:
centered lines with the PDF's sizes (x0.65) and gaps (blank paragraphs), pictures embedded as PNG.
usage: cover.py PDF TEMPLATE.byzx OUT.byzx"""
import sys, json, copy, base64, html
import pymupdf as fitz
import textdecode as T
PX = 1122.52/709          # Neanes px per PDF pt (vertical)
BLANK = 30.0              # height of an empty paragraph in px (calibrated in Neanes)
SPAN = ("<span style=\"color:{c};font-size:{fs}pt;\"><span style=\"background-color:transparent;font-family:'GFS Didot',serif;"
        "font-style:normal;font-variant:normal;font-weight:400;text-decoration:none;vertical-align:baseline;white-space:pre-wrap;\">{t}</span></span>")
def main(pdf, tpl, out, page=1, ymax=1e9):   # ymax: 2015-06-21 cover shares page 1 with Matins
    d = fitz.open(pdf); p = d[page-1]
    items = []
    for l in T.page_lines(p):
        if T.is_running_header(l, p) or l['y'] > ymax: continue
        top = l['y']-l['size']*0.8
        items.append(('t', top, l['y']+l['size']*0.25, l))
    W = p.rect.width
    for info in p.get_image_info(xrefs=True):
        x0, y0, x1, y1 = info['bbox']
        if x1-x0 < 40: continue
        pix = fitz.Pixmap(d, info['xref'])
        if pix.alpha or pix.n > 3: pix = fitz.Pixmap(fitz.csRGB, pix)
        w = round((x1-x0)*793.7/W); h = round((y1-y0)*PX)
        from PIL import Image; import io
        im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('L').point(lambda v: 255 if v > 225 else v)   # paper tint -> white
        bio = io.BytesIO(); im.save(bio, 'PNG')
        items.append(('i', y0, y1, (base64.b64encode(bio.getvalue()).decode(), w, h)))
    items.sort(key=lambda t: t[1])
    parts = []; prev = 19.2/PX           # page top margin
    i = 0
    while i < len(items):
        k, top, bot, obj = items[i]
        parts.append('<p>&nbsp;</p>' * max(0, round((top-prev)*PX/BLANK)))
        if k == 'i':
            b, w, h = obj
            parts.append(f'<figure class="image"><img style="aspect-ratio:{w}/{h};" src="data:image/png;base64,{b}" width="{w}" height="{h}"></figure>')
            prev = bot; i += 1; continue
        # consecutive lines of the same size/colour with normal leading = one paragraph with <br>
        grp = [obj]; j = i+1
        while j < len(items) and items[j][0] == 't' and items[j][3]['size'] == obj['size'] and \
                items[j][3]['y']-grp[-1]['y'] < obj['size']*1.6 and all(s['red'] for s in items[j][3]['segs']) == all(s['red'] for s in obj['segs']):
            grp.append(items[j][3]); j += 1
        fs = round(obj['size']*0.65)
        lines = [''.join(SPAN.format(c='#ff0000' if s['red'] else '#000000', fs=fs, t=html.escape(s['text'])) for s in l['segs']) for l in grp]
        parts.append('<p style="text-align:center;">' + '<br>'.join(lines) + '</p>')
        prev = items[j-1][2]; i = j
    t = json.load(open(tpl, encoding='utf-8'))
    doc = {k: copy.deepcopy(t[k]) for k in ('version', 'appVersion', 'pageSetup', 'paragraphStyles', 'headers', 'footers') if k in t}
    rich = {'elementType': 'RichTextBox', 'content': ''.join(parts), 'contentBottom': '', 'contentLeft': '', 'contentRight': '', 'contentCenter': '',
            'modeChangePhysicalNote': 'Pa', 'modeChangeScale': 'Diatonic', 'modeChangeBpm': 120, 'height': 1038, 'marginTop': 0, 'marginBottom': 0, 'id': 1}
    doc['staff'] = {'elements': [rich, {'elementType': 'Empty', 'id': 2}], 'lyrics': {'text': ''}}
    json.dump(doc, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main(*sys.argv[1:4])
