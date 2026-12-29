#!/usr/bin/env python3
"""Decode the legacy polytonic BKLogosPol text of Stanitsas booklets into Unicode, and turn
text-only page ranges into Neanes RichTextBox HTML.

The font maps polytonic letters onto Latin/symbol codes; the same code can mean two letters
(e.g. 'K' = Κ or Ἀ), so decoding goes by the glyph id (pymupdf texttrace), not by the code.

usage (test):  textdecode.py PDF PAGE [PAGE2]   -> prints decoded lines
"""
import re, sys, unicodedata, html
import pymupdf as fitz

# glyph id -> text, regular BKLogosPol
REG = {169:'ἳ', 377:'Ὥ', 338:'Ἆ', 353:'Ἧ', 379:'Ὧ', 417:'ᾞ', 193:'ἆ', 404:'ᾑ', 162:'ϛ', 483:'ῼ', 18: '/', 489: '·', 490: '·', 342: 'Ἒ', 343: 'Ἓ', 10: '’', 131: '΄', 135: 'μ', 137: 'Ω', 140: 'Δ', 141: 'ου', 147: '’', 148: '·', 167: 'ὢ', 170: 'ὓ',
       172: 'ΐ', 174: 'ῤ', 175: '’', 178: 'ὰ', 179: 'ὲ', 180: 'ὴ', 181: 'ὶ', 182: 'ὸ', 183: 'ὺ', 184: 'ὼ',
       187: 'ἢ', 190: 'ὃ', 194: 'ἦ', 195: 'ἶ', 196: 'ὖ', 202: 'ὗ', 203: 'ὧ', 204: 'ᾶ', 205: 'ῆ', 206: 'ῖ',
       207: 'ῦ', 208: 'ῶ', 209: 'ἀ', 210: 'ἐ', 211: 'ἠ', 213: 'ἰ', 214: 'ὀ', 215: 'ὐ', 216: 'ὠ', 217: 'ἁ',
       218: 'ἑ', 220: 'ἡ', 221: 'ἱ', 222: 'ὁ', 223: 'ὑ', 224: 'ὡ', 226: 'ἄ', 227: 'ἔ', 228: 'ἤ', 229: 'ἴ',
       230: 'ὄ', 231: 'ὔ', 232: 'ὤ', 239: 'ῥ', 244: '·', 246: 'ἅ', 247: 'ἕ', 248: 'ἥ', 249: 'ἵ', 262: 'ὅ',
       265: 'ὕ', 272: 'ὥ', 308: 'ϊ', 309: 'ϋ', 310: 'ΐ', 332: 'Ἀ', 333: 'Ἁ', 336: 'Ἄ', 337: 'Ἅ', 340: 'Ἐ',
       341: 'Ἑ', 344: 'Ἔ', 345: 'Ἕ', 347: 'Ἡ', 352: 'Ἦ', 354: 'Ἰ', 355: 'Ἱ', 359: 'Ἵ', 362: 'Ὀ', 363: 'Ὁ',
       367: 'Ὅ', 368: 'Ὑ', 373: 'Ὡ', 391: 'ᾄ', 392: 'ᾅ', 395: 'ᾈ', 400: 'ᾍ', 401: 'ᾅ', 409: 'ἦ', 410: 'ᾗ',
       419: 'ᾠ', 426: 'ᾧ', 427: 'ᾨ', 438: 'ᾳ', 439: 'ᾴ', 440: 'ᾷ', 447: 'ῃ', 448: 'ῄ', 449: 'ῇ', 454: 'ῇ',
       473: 'ῳ', 474: 'ῴ', 475: 'ῷ', 491: '«', 492: '»', 36: 'Α', 37: 'Β', 40: 'Ε', 46: 'Κ', 48: 'Μ', 50: 'Ο',
       51: 'Ρ', 55: 'Τ', 59: 'Χ', 60: 'Υ', 61: 'Ζ',
       471: 'Ῥ', 370: 'Ὕ', 201: 'ἷ', 351: 'Ἥ', 191: 'ὃ', 200: 'ἧ', 311: 'ΰ', 376: 'Ὤ', 186: 'ἂ',   # 2015-12-27
       346: 'Ἠ', 358: 'Ἴ', 407: 'ᾔ', 219: 'ἓ', 350: 'Ἤ', 366: 'Ὄ', 79: 'Ἰ',
       360: 'Ἶ', 365: 'Ὃ', 399: 'ᾌ', 372: 'Ὠ', 163: 'ἒ', 361: 'Ἷ', 188: 'ὂ',   # 2015-11-29
       168: 'ἃ', 260: 'ά', 278: 'έ', 279: 'ή', 280: 'ί', 314: '΄', 349: 'Ἣ', 380: 'ά', 381: 'έ', 382: 'ή', 383: 'ί', 384: 'ό', 385: 'ύ', 386: 'ώ', 387: 'ἀ', 457: 'ΐ', 480: '͵', 197: 'ὦ', 403: 'ᾐ', 393: 'ᾆ', 423: 'ᾤ', 212: '΄', 522: 'ϟ', 348: 'Ἢ', 374: 'Ὢ', 378: 'Ὦ'}   # 2021-01-17
BREATH = {225: '\u0313\u0301', 243: '\u0314\u0301', 192: '\u0313\u0342', 176: '̔', 326: '̓'}       # breathing written before a capital
BOLD = {5:'"', 483:'ῼ', 18: '/', 260: 'ά', 278: 'έ', 279: 'ή', 280: 'ί', 314: '΄', 135: 'μ', 140: 'Δ', 178: 'ὰ', 181: 'ὶ', 182: 'ὸ', 195: 'ἶ', 205: 'ῆ', 207: 'ῦ', 210: 'ἐ', 213: 'ἰ',
        215: 'ὐ', 221: 'ἱ', 224: 'Ὡ', 332: 'Ἀ', 340: 'Ἐ', 341: 'Ἑ', 345: 'Ἕ', 347: 'Ἡ', 354: 'Ἰ', 368: 'Ὑ',
        370: 'Ὕ', 427: 'ᾠ', 491: '«', 492: '»'}

STIGMA = re.compile(r'(?:(?<=[ (])|^)΄')      # the numeral ϛ΄ is written with an image for the letter: only the ΄ is text

def decode_span(sp):
    bold = 'Bold' in sp['font']; M = {**{k: v for k, v in REG.items() if k >= 160}, **BOLD} if bold else REG
    out = []; pend = None
    for ch in sp['chars']:
        u, gid = ch[0], ch[1]
        if not bold and gid in BREATH: pend = BREATH[gid]; continue
        if pend == '̓' and out and abs(ch[3][3]-out[-1][1][3]) > 3: out.append(('’', out[-1][1])); pend = None      # 2021-01-17 p75: elision mark at the end of a line ('ἀλλ’')
        t = M.get(gid, chr(u))
        if t == 'µ': t = 'μ'
        if t == '∆': t = 'Δ'
        if pend == '̓' and (not t.isupper() or len(unicodedata.normalize('NFD', t)) > 1): out.append(('’', ch[3])); pend = None      # elision mark before a lowercase letter (δ’ ἀντὶ)
        if pend:
            t = unicodedata.normalize('NFC', t + pend); pend = None
        out.append((t, ch[3]))
    return out

def page_lines(page, y0=-1, y1=1e9):
    """Decoded lines of one page between y0 and y1: [{y,x0,x1,size,red,bold,text}] incl. drop caps."""
    spans = []; drops = []
    for sp in page.get_texttrace():
        if not sp['chars']: continue
        bb = sp['bbox']
        if sp.get('type') == 3 or bb[1] > page.rect.height: continue      # 2021-03-07 p96, p69: invisible text, text below the page
        plain = (13.5 <= sp['size'] < 20 and any(n in sp['font'] for n in ('Garamond', 'TimesNewRoman', 'YuGothic'))) or (11.5 <= sp['size'] < 20 and 'Arial' in sp['font'])      # 2021-03-07 p76: the synaxarion set in ordinary fonts
        red = sp['color'][0] > 0.5 and sp['color'][1] < 0.5
        if 'BKLogosPol' not in sp['font'] and not plain:
            if not (y0 <= bb[1] < y1): continue
            if sp['size'] >= 30: drops.append(dict(bbox=bb, text=''.join(chr(c[0]) for c in sp['chars']), red=red))
            continue
        chars = [(chr(c[0]), c[3]) for c in sp['chars']] if plain else decode_span(sp)
        if not chars: continue
        # a text-show op can run over several lines: split it by the y of each char
        cur = None
        for t, bb in chars:
            if not (y0 <= (bb[1]+bb[3])/2 < y1): continue   # one text-show op can hold several lines (e.g. page number + rubric): range by char
            yb = round(bb[3])
            if bb[1] > page.rect.height: continue
            if not t.strip() and (cur is None or abs(yb-cur['y']) > 3): continue      # 2021-03-28 p72: spaces in front do not count for the place of the line
            if cur is None or abs(yb-cur['y']) > 3:
                cur = dict(y=yb, x0=bb[0], x1=bb[2], size=22 if plain else round(sp['size']), gap=sp['size']*0.18, red=red, bold='Bold' in sp['font'], chars=[]); spans.append(cur)
            cur['chars'].append((t, bb)); cur['x1'] = max(cur['x1'], bb[2]); cur['x0'] = min(cur['x0'], bb[0])
    spans.sort(key=lambda s: (s['y'], s['x0']))
    lines = []
    for s in spans:
        last = lines[-1]['spans'][-1] if lines else None
        # same baseline but another size far to the right (e.g. «Ἦχος Γα» and the credit «Θρ. Στανίτσα»): a line of its own
        # red «ᾨδὴ α΄.» at the left and «Ἦχος ...» in the middle of the same baseline (2015-12-27 p45): two lines
        modehead = last is not None and last['red'] and not s['red'] and s['x0']-last['x1'] > 30 and ''.join(t for t, _ in s['chars']).strip().startswith('Ἦχος')
        modehead2 = last is not None and s['red'] and not last['red'] and lines[-1]['spans'][0]['x0']-s['x1'] > 30 and ''.join(t for t, _ in lines[-1]['spans'][0]['chars']).strip().startswith('Ἦχος')   # 2021-01-03 p50: same, black part first
        if lines and abs(lines[-1]['y']-s['y']) <= 3 and not modehead and not modehead2 and not (abs(last['size']-s['size']) >= 3 and (s['x0']-last['x1'] > 30 or last['x0']-s['x1'] > 30)): lines[-1]['spans'].append(s)
        else: lines.append(dict(y=s['y'], spans=[s]))
    res = []
    for ln in lines:
        segs = []; prev_x1 = None
        for s in sorted(ln['spans'], key=lambda s: s['x0']):
            txt = ''
            for t, bb in s['chars']:
                if prev_x1 is not None and bb[0]-prev_x1 > s['gap'] and not txt.endswith(' '): txt += ' '
                txt += t; prev_x1 = bb[2]
            txt = STIGMA.sub('ϛ΄', txt)
            txt = re.sub(r'(?<=[βγδζθκλμπτφχρ]) ’(?=[α-ωἀ-ῼ])', '’ ', txt)      # 2021-01-03: elision, 'ἐπ ’οὐδενὸς' -> 'ἐπ’ οὐδενὸς'
            segs.append(dict(text=txt, red=s['red'], bold=s['bold'], size=s['size']))
        x0 = min(s['x0'] for s in ln['spans']); x1 = max(s['x1'] for s in ln['spans'])
        dropcap = False; tx0 = x0
        for d in drops:
            if d.get('line') is None:
                cands = [l for l in lines if min(s['x0'] for s in l['spans']) >= d['bbox'][2]-3 and not ''.join(t for s in l['spans'] for t, _ in s['chars']).startswith('Ἦχος') and max(s['size'] for s in l['spans']) <= 24]
                if cands:
                    top = lambda l: l['y']-max(s['size'] for s in l['spans'])*0.75
                    d['line'] = min(cands, key=lambda l: abs(top(l)-d['bbox'][1]))
            if d.get('line') is ln and not d.get('used'):
                d['used'] = True; segs[0]['text'] = d['text'].replace('∆', 'Δ') + segs[0]['text'].lstrip(); x0 = d['bbox'][0]; dropcap = True
        res.append(dict(y=ln['y'], x0=x0, x1=x1, segs=segs, size=max(s['size'] for s in ln['spans']), dropcap=dropcap, tx0=tx0))
    return res

RUNNING = ('ΔΕΚΕΜΒΡΙΟΥ', 'ΙΑΝΟΥΑΡΙΟΥ', 'ΦΕΒΡΟΥΑΡΙΟΥ', 'ΜΑΡΤΙΟΥ', 'ΑΠΡΙΛΙΟΥ', 'ΜΑΪΟΥ', 'ΙΟΥΝΙΟΥ', 'ΙΟΥΛΙΟΥ',
           'ΑΥΓΟΥΣΤΟΥ', 'ΣΕΠΤΕΜΒΡΙΟΥ', 'ΟΚΤΩΒΡΙΟΥ', 'ΝΟΕΜΒΡΙΟΥ')

def is_running_header(ln, page):
    t = ''.join(s['text'] for s in ln['segs'])
    import re
    if re.match(r'^\s*\d*\s*[Α-Ω]?Τῇ \d+[ῃᾳῇηα] [Α-ΩΪ]+ \d{4}\s*\d*\s*$', t): return True
    if ln['y'] < 62 and (re.match(r'^\s*\d+\s+[Α-Ω][Α-ΩΪΫ ().]{9,}$', t) or re.match(r'^[Α-Ω][Α-ΩΪΫ ().]{9,}\d+\s*$', t)): return True      # 2015-04-12: 'ΑΚΟΛΟΥΘΙΑ ΑΝΑΣΤΑΣΕΩΣ 13'
    return t.strip().isdigit() or ((ln['y'] < 45 or ln['y'] > page.rect.height-40) and any(m in t for m in RUNNING))

def paragraphs(doc, start, end, left=None, right=None, keep=None):
    """start/end = (page, y). Returns [{align, segs:[{text,red,bold,size}]}]"""
    paras = []; cur = None
    for pn in range(start[0], end[0]+1):
        page = doc[pn-1]
        lo = start[1] if pn == start[0] else -1; hi = end[1] if pn == end[0] else 1e9
        full = [l for l in page_lines(page) if not is_running_header(l, page) and l['size'] in (22, 24)]
        lines = [l for l in page_lines(page, lo, hi) if not is_running_header(l, page) and (keep is None or keep(pn, l))]
        L = left if left is not None else min((l['x0'] for l in full), default=50)
        R = right if right is not None else max((l['x1'] for l in full), default=450)
        Rall = max((l['x1'] for l in page_lines(page) if not is_running_header(l, page)), default=R)
        for ln in lines:
            # rule: follow the original's alignment. A line is centred when it is indented and its middle sits on the
            # middle of the text block or of the page (the block edges can come from a line that is itself centred)
            mid = (ln['x0']+ln['x1'])/2
            centered = (ln['x0'] > L+20 and abs(mid-(L+R)/2) < 12) or (ln['x0'] > page.rect.width*0.15 and abs(mid-page.rect.width/2) < 8)
            if ln['x0'] > L+20 and (''.join(s['text'] for s in ln['segs']).strip() == 'Στίχοι' or (ln['size'] == 22 and cur is not None and cur['centered'])): centered = True      # 2021-03-28 p72: verses of the synaxarion set in with tabs
            right = not centered and ln['x0'] > page.rect.width*0.5 and ln['x1'] > Rall-4   # e.g. «Ἀπόδοσις / Θρ. Στανίτσα»
            allred = all(s['red'] for s in ln['segs'])
            newp = (cur is None or ln['dropcap'] or centered or cur['centered'] or right or cur.get('right') or allred != cur['red']
                    or ln['size'] != cur['size'] or cur['short'] or ln['x0'] > L+8
                    or (len(ln['segs']) > 1 and ln['segs'][0]['red'] and not ln['segs'][1]['red'] and len(ln['segs'][0]['text'].strip()) == 1))      # 2021-03-14 p64: a red first letter starts a paragraph
            # 2015-06-21: a verse («Στίχ. ...») goes on with a hanging indent: same paragraph while its lines reach the right edge
            if newp and cur is not None and not (ln['dropcap'] or centered or right or allred or cur['short'] or cur['centered'] or cur.get('right')) \
                    and ln['size'] == cur['size'] and ''.join(s['text'] for s in cur['segs']).lstrip().startswith('Στίχ') and not ''.join(s['text'] for s in ln['segs']).lstrip().startswith('Στίχ'): newp = False
            # 2021-03-21 p128: a line that goes on in lower case is the same paragraph, also when the line before was all red and this one is not
            first = next((ch for ch in ''.join(s['text'] for s in ln['segs']) if ch.isalpha()), 'Α')
            if newp and cur is not None and first.islower() and not (ln['dropcap'] or centered or right or cur['short'] or cur['centered'] or cur.get('right')) and ln['size'] == cur['size'] \
                    and ln['x0'] <= L+8 and sum(s['text'].count('(') for s in cur['segs']) >= sum(s['text'].count(')') for s in cur['segs']): newp = False
            if newp:
                cur = dict(align='center' if centered else 'right' if right else 'justify', segs=[], centered=centered, right=right, red=allred, size=ln['size'], short=False)
                paras.append(cur)
            for si, s in enumerate(ln['segs']):
                t = s['text']
                if cur['segs']:
                    last = cur['segs'][-1]
                    if si == 0:          # joining onto the previous line
                        if last['text'].endswith('-'): last['text'] = last['text'][:-1]
                        elif not last['text'].endswith(' '): t = ' ' + t.lstrip()
                    if last['red'] == s['red'] and last['bold'] == s['bold']: last['text'] += t; continue
                cur['segs'].append(dict(s, text=t))
            cur['short'] = ln['x1'] < R-25 and not ''.join(s['text'] for s in ln['segs']).endswith('-')
    return paras

SPAN = ("<span style=\"color:{c};font-size:{fs}pt;\"><span style=\"background-color:transparent;font-family:'GFS Didot',serif;"
        "font-style:normal;font-variant:normal;font-weight:{w};text-decoration:none;vertical-align:baseline;white-space:pre-wrap;\">{t}</span></span>")

def to_html(paras, body=15):
    out = []
    for p in paras:
        parts = []
        for s in p['segs']:
            fs = body if s['size'] <= 24 else (18 if s['size'] <= 30 else 22)
            if s['size'] < 23: fs = body - 1
            parts.append(SPAN.format(c='#ff0000' if s['red'] else '#000000', fs=fs, w=700 if s['bold'] else 400, t=html.escape(s['text'].strip() if len(p['segs']) == 1 else s['text'])))
        out.append('<p style="text-align:%s;">%s</p>' % (p['align'], ''.join(parts)))
    return ''.join(out)

if __name__ == '__main__':
    d = fitz.open(sys.argv[1]); a = int(sys.argv[2]); b = int(sys.argv[3]) if len(sys.argv) > 3 else a
    for p in paragraphs(d, (a, -1), (b, 1e9)):
        print(('[C] ' if p['align'] == 'center' else '') + ''.join(('{' + s['text'] + '}') if s['red'] else s['text'] for s in p['segs']))
