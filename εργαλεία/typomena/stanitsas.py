#!/usr/bin/env python3
"""Split a Stanitsas service booklet PDF into per-section Neanes files (music + text).

usage: stanitsas.py PLAN.json
PLAN = {"pdf": ..., "work": "w1206", "template": "...byzx", "outdir": "...",
        "modes": [[page, y, templateId], ...]      # every 'Ἦχος' mode heading of the music (y = baseline)
        "outputs": [{"file": "03 Θεός Κύριος.byzx", "start": [14, 0], "end": [17, 373]}, ...]}
Needs WORK/imgs.json + items.json from extract.py (whole PDF).
Inside an output range: lyric lines (20pt) = music, run through convert.py; 28pt lines = titles;
other text = RichTextBox paragraphs; short red lines between music lines = rubrics in the music."""
import json, sys, copy, os
import pymupdf as fitz
import textdecode as T
import convert as C

HERE = os.path.dirname(os.path.abspath(__file__))
NEUMES = []
START = {200: 'Thi', 201: 'Vou', 202: 'Pa', 203: 'Vou', 100: 'Pa', 101: 'Ke', 103: 'Ke', 104: 'Thi', 300: 'Ga', 301: 'Ga', 302: 'Pa',
         400: 'Thi', 401: 'Thi', 402: 'Pa', 403: 'Vou', 404: 'Vou', 405: 'Thi', 500: 'Pa', 501: 'Ke', 5010: 'Ke', 506: 'Ke', 5001: 'Pa',   # 2015-12-27: 5010 = 501 with plain Ke, 5001 = 500 with general flat over Pa
         503: 'Zo', 600: 'Pa',
         601: 'Vou', 602: 'Thi', 603: 'Thi', 700: 'Ga', 701: 'ZoLow', 7020: 'ZoLow', 7030: 'Thi', 7031: 'ZoLow', 3011: 'Ga', 800: 'Ni', 801: 'Ga', 8010: 'Ga', 3001: 'Ga', 3003: 'Ga', 1010: 'Ke', 1011: 'Ke', 3020: 'Pa', 6020: 'Thi', 604: 'PaHigh', 5002: 'Pa', 4003: 'Thi', 6030: 'Thi'}   # 2015-06-21: 8010 = 801 with Ga + low Ni fthora, 3001 = 300 with Ga fthora
TITLE = {'elementType': 'TextBox', 'alignment': 'center', 'color': '#FF0000', 'content': '', 'contentBottom': '', 'contentLeft': '',
         'contentCenter': '', 'contentRight': '', 'fontSize': 26.666666666666668, 'fontFamily': 'GFS Didot', 'strokeWidth': 0,
         'fontSubfamily': 'Regular', 'height': 40, 'marginTop': 0, 'marginBottom': 0}
RICH = {'elementType': 'RichTextBox', 'content': '', 'contentBottom': '', 'contentLeft': '', 'contentRight': '', 'contentCenter': '',
        'modeChangePhysicalNote': 'Pa', 'modeChangeScale': 'Diatonic', 'modeChangeBpm': 120, 'height': 40, 'marginTop': 0, 'marginBottom': 0}

def ismode(t): return t.startswith('Ἦχος') and len(t.rstrip(' ()')) <= 10 and not t.endswith('΄.')      # 2021-01-17 p49: 'Ἦχος Ζω (  )'

def ltext(l): return ''.join(s['text'] for s in l['segs']).strip()

MARKY = -6
MARKS = []            # plan key 'marks': [[page, y of the red text, page, lyric y, x, text]] = small red marks over the neumes -> red annotation
TEXTLINES = set()     # plan key 'textLines': [[page,y]] = black 20pt lines without neumes (acrostics) -> text, not lyrics
def is_textline(pn, l): return any(p == pn and abs(y-l['y']) < 4 for p, y in TEXTLINES)

def classify(doc, start, end):
    """ordered list of (page, line, kind) with kind in lyric/title/mode/text"""
    out = []
    for pn in range(start[0], end[0]+1):
        page = doc[pn-1]
        lo = start[1] if pn == start[0] else -1; hi = end[1] if pn == end[0] else 1e9
        for l in T.page_lines(page, lo, hi):
            if T.is_running_header(l, page): continue
            t = ltext(l)
            if l['size'] <= 21 and all(s['red'] for s in l['segs']) and t:   # red 20pt line = composer/credit ("Ἀπόδοσις", "Θρ. Στανίτσα")
                if len(t) > 1 and t[0].isupper() and t[1].isupper(): l['segs'][0]['text'] = l['segs'][0]['text'].lstrip()[1:]   # drop cap merged in front
                k = 'text'
            elif l['size'] <= 21: k = 'text' if is_textline(pn, l) else 'lyric'
            elif l['size'] >= 26 and l['size'] < 32 and pn > 2: k = 'title'
            elif t[1:].startswith('Ἦχος') and t[0].isupper() and len(t) <= 11 and l['size'] == 24:   # 2015-11-29 p132: drop cap merged in front ('ΑἮχος Πα')
                l['segs'][0]['text'] = l['segs'][0]['text'].lstrip()[1:]; k = 'mode'
            elif ismode(t) and l['size'] == 24: k = 'mode'
            else: k = 'text'
            out.append((pn, l, k))
    return out

def plan_output(doc, o, modes, H):
    """-> list of blocks: ('title', text) | ('text', start, end, keep) | ('music', section dict, rubrics)"""
    lines = [x for x in classify(doc, tuple(o['start']), tuple(o['end'])) if not any(x[0] == p and abs(x[1]['y']-y) < 3 for p, y in o.get('skip', []))]      # 2021-03-07 p143: the next piece's title beside the last music line
    blocks = []; i = 0; n = len(lines); pending = None
    def top(p, l): return (p, l['y']-l['size'])
    while i < n:
        pn, l, k = lines[i]
        if k == 'title':
            blocks.append(('title', ltext(l))); i += 1; continue
        if k == 'lyric' or k == 'mode':
            # a music run: from here while lyric lines (or short red rubrics between them) continue
            mode = None
            if k == 'mode':
                mk = [m for m in modes if m[0] == pn and abs(m[1]-l['y']) < 6]
                mode = mk[0][2] if mk else None
                s0 = (pn, l['y']+1); i += 1
            else:
                prev = lines[i-1] if i > 0 else None
                s0 = (pn, prev[1]['y']+1) if prev and prev[0] == pn else (pn, -1 if pn != o['start'][0] else o['start'][1])
                if prev and prev[0] == pn and prev[2] == 'text' and not any(m[0] == pn and abs(m[1]-prev[1]['y']) < 15 for m in modes) and any(p == pn and prev[1]['y']-22 < y < prev[1]['y'] for p, y in NEUMES): s0 = (pn, prev[1]['y']-32)      # 2021-02-07 p147: starting signs printed at the end of the last text line
            rub = []; last = None; j = i
            while j < n:
                pj, lj, kj = lines[j]
                if kj == 'lyric': last = (pj, lj); j += 1; continue
                t = ltext(lj)
                nxt = next(((pp, ll) for pp, ll, kk in lines[j+1:] if kk != 'text' or len(ltext(ll)) > 30), None)
                red = all(s['red'] for s in lj['segs'])
                # 2015-06-21 p22: red «Ἑτέρα θέσις:» with black dots («and so on») at the end of the same music line
                dots = [s for s in lj['segs'] if not s['red']]
                if not red and lj['segs'][0]['red'] and all(not s['text'].strip(' .') for s in dots) and last is not None:
                    red = True; t = ''.join(s['text'] for s in lj['segs'] if s['red']).strip()
                    rub.append(dict(page=pj, y=lj['y']-lj['size']*0.8, x=lj['x1']-20, text=dots[-1]['text'].strip(), inline=True, color='#000000'))
                if kj == 'text' and not red and last is not None and nxt and t.strip(' .') == '' and nxt[0] == pj and nxt[1]['y']-lj['y'] < 30:   # 2016-12-25 p115: '....' at the end of a music line
                    rub.append(dict(page=pj, y=lj['y']-lj['size']*0.8, x=lj['x0'], text=t, inline=True, color='#000000')); j += 1; continue
                if kj == 'text' and not red and last is not None and nxt and not lj['segs'][0]['red'] and lj['segs'][0]['text'].strip(' .') == '' and len(lj['segs']) > 1 \
                        and all(s['red'] or not s['text'].strip(' .') for s in lj['segs']) and len(t) <= 40 and nxt[0] == pj and nxt[1]['y']-lj['y'] < 30:      # 2021-02-07 p110: '.... ἢ καὶ οὕτως·' at the end of a music line
                    dt = ''.join(s['text'] for s in lj['segs'] if not s['red']).strip(); rt = ''.join(s['text'] for s in lj['segs'] if s['red']).strip()
                    rub.append(dict(page=pj, y=lj['y']-lj['size']*0.8, x=lj['x0'], text=dt, inline=True, color='#000000'))
                    rub.append(dict(page=pj, y=lj['y']-lj['size']*0.8, x=lj['x0']+40, text=rt, inline=True)); j += 1; continue
                if kj == 'text' and red and len(t) <= 30 and (last is not None or (mode and len(t) <= 3 and lj['x0'] < 100)) and nxt and lines[[x[1] for x in lines].index(nxt[1])][2] == 'lyric' \
                        and (nxt[0] > pj or nxt[1]['y']-lj['y'] < 90):
                    if any(m[0] == pj and abs(m[1]-lj['y']) < 4 for m in MARKS): j += 1; continue      # placed as annotation over its note
                    if len(t) > 1 and t[0].isupper() and t[1] == '(': t = t[1:]; lj['x0'] = lj.get('tx0', lj['x0'])      # drop cap merged in front: 'Ε(δίς)'
                    if lj.get('dropcap') and len(t) > 1 and t[0].isupper() and (t[1].isupper() or t[1].istitle()): t = t[1:]; lj['x0'] = lj['tx0']      # 2016-12-25 p88: 'Αᾈσματικόν'
                    r = dict(page=pj, y=lj['y']-lj['size']*0.8, x=lj['x0'], text=t,
                             inline=lj['x0'] > 250 or any(p == pj and abs(y-lj['y']+lj['size']*.6) < 12 for p, y in NEUMES) and not (nxt[0] == pj and nxt[1]['y']-lj['y'] < 40) or (lj['x0'] < 100 and nxt[0] == pj and nxt[1]['y']-lj['y'] < 40)
                                    or (nxt[0] == pj and nxt[1]['y']-lj['y'] < 30 and lj['x0'] > nxt[1]['x0']+10))   # sits in the neume row of the next lyric line, after its first notes
                    if rub and rub[-1]['inline'] and rub[-1]['x'] > 250 and lj['x0'] < 100 and r['inline'] and not rub[-1]['text'].rstrip().endswith((':', '.', ')')):
                        r['text'] = rub[-1]['text'].rstrip()+' '+t; rub.pop()   # the rubric continues on the next line: keep it whole
                    rub.append(r); j += 1; continue
                break
            if last is None:
                if mode: pending = mode          # heading followed by a rubric ('ᾨδὴ γ΄.'): its music comes next
                i = j; continue
            if j < n: e0 = top(lines[j][0], lines[j][1]); e0 = (e0[0], e0[1]-1)
            else: e0 = tuple(o['end'])
            tail = [y for p, y in NEUMES if p == last[0]+1 == e0[0] and y < e0[1]-8]      # 2021-01-17 p151: the end of the melody (dotted vareia, martyria) alone at the top of the next page
            if tail: e0 = (e0[0], max(tail)+45)
            elif e0[0] == last[0] and (t2 := [y for p, y in NEUMES if p == last[0] and last[1]['y']+12 < y < e0[1]-5]): e0 = (e0[0], max(e0[1], max(t2)+45))      # 2015-03-15 p138: the same on one page, close over the next title
            elif e0[0] > last[0]: e0 = (last[0], 1e4)          # ends with the page of its last lyric line
            sec = dict(start=list(s0), end=list(e0), title='')
            if not mode and pending: mode = pending
            pending = None
            if mode: sec.update(modeKey=mode, startNote=START[mode], headerHeight=0)
            blocks.append(('music', sec, rub)); i = j; continue
        # text run
        j = i
        while j < n and lines[j][2] == 'text': j += 1
        s = top(lines[i][0], lines[i][1]); s = (s[0], s[1]-1)
        e = (lines[j-1][0], lines[j-1][1]['y']+2)
        blocks.append(('text', s, e)); i = j
    return blocks

def main(planp):
    P = json.load(open(planp, encoding='utf-8')); doc = fitz.open(P['pdf'])
    TEXTLINES.update(map(tuple, P.get('textLines', []))); MARKS[:] = P.get('marks', [])
    _r = {}
    for m in MARKS: _r.setdefault((m[0], m[1]), []).append((m[4], m[5]))
    C.MARKTXT = {(p, ''.join(t for _, t in sorted(v)).replace(' ', '')) for (p, _), v in _r.items()}
    W = P['work'].rstrip('/')+'/'; os.makedirs(P['outdir'], exist_ok=True)
    _g = json.load(open(P.get('glyphs', HERE+'/glyphs.json'), encoding='utf-8'))
    NEUMES[:] = [(m['page'], m['y0']+(m['y1']-m['y0'])*.17) for m in json.load(open(W+'imgs.json')) if _g.get(m['id'], {}).get('role') in C.BASES]
    tpl = json.load(open(P['template'], encoding='utf-8')); MK = json.load(open(os.path.join(HERE, 'modekeys.json'), encoding='utf-8'))
    modes = P['modes']; report = []
    # last mode heading before a position (for music that continues without its own heading)
    def mode_before(pos):
        b = [m for m in modes if (m[0], m[1]) < tuple(pos)]
        return b[-1][2] if b else None
    for o in P['outputs']:
        if 'Εξώφυλλο' in o['file']:          # cover: same layout as the PDF page, pictures embedded
            import cover; cover.main(P['pdf'], P['template'], os.path.join(P['outdir'], o['file']), o['start'][0], o['end'][1])
            report.append((o['file'], 0, 0)); continue
        blocks = plan_output(doc, o, modes, None)
        secs = []; rubs = []
        for b in blocks:
            if b[0] == 'music':
                sec = b[1]
                if not secs and 'modeKey' not in sec:   # first music of the file without its own heading: carry the mode
                    m = mode_before(sec['start'])
                    if m: sec.update(modeKey=m, startNote=START[m])
                secs.append(sec); rubs += b[2]
        els_by = {}
        if secs:
            cfg = dict(pdf=P['pdf'], work=P['work'], sections=secs, rubrics=rubs, glyphs=P.get('glyphs', os.path.join(HERE, 'glyphs.json')), lyrfix=P.get('lyrfix', {}))
            C.log.clear(); C.load(cfg)
            C.MANUAL = {tuple(x) for x in P.get('manualMartyria', [])}
            C.HEADS = [(m[0], m[1]) for m in P['modes']]
            C.FORCE = {(x[0], x[1]): (x[2], x[3]) for x in P.get('octaveMartyria', [])}
            els_by = {si: C.run(si) for si in range(len(secs))}
            for body in els_by.values():
                for pg, ly, mk, *how in P.get('startMarks', []):      # a piece that starts again from its mode's base without a printed heading
                    k = next((k for k, e in enumerate(body) if e.get('_ln') and tuple(e['_ln']) == (pg, ly)), None)
                    if k is None: continue
                    if body[k-1]['elementType'] == 'DropCap': k -= 1
                    if how and body[k]['elementType'] == 'DropCap':      # startMarks 4th item 'inline' (2021-01-10 p108): the martyria stands before the drop cap, on its line
                        body[k]['_mid'] = True
                        body.insert(k, {'elementType': 'Martyria', 'auto': False, 'note': mk, 'rootSign': 'Alpha', 'scale': how[1] if len(how) > 1 else 'Diatonic', '_start': mk, '_hand': True}); continue
                    if isinstance(mk, str):      # hand-set martyria at the end of the line before
                        body[k-1].pop('lineBreak', None); body[k-1].pop('lineBreakType', None)
                        body.insert(k, {'elementType': 'Martyria', 'auto': False, 'note': mk, 'rootSign': 'Alpha', 'scale': 'Diatonic', 'alignRight': True, '_start': mk}); continue
                    body.insert(k, dict(copy.deepcopy(MK[str(mk)]), _start=START[mk]))
                for pg, ly, x, ox, oy, notes in P.get('alternateLines', []):      # 2016-12-25 p18: small red alternative phrase over the notes (διπλή μουσική φράση)
                    ns = [e for e in body if e['elementType'] == 'Note' and e.get('_ln') and e['_ln'][0] == pg and abs(e['_ln'][1]-ly) < 6]
                    if ns: min(ns, key=lambda e: abs(e['_x']-x)).setdefault('alternateLines', []).append({'elementType': 'AlternateLine', 'x': ox, 'y': oy, 'elements': [dict(elementType='Note', **q) for q in notes]})
                for _, _, pg, ly, x, t in MARKS:
                    ns = [e for e in body if e['elementType'] == 'Note' and e['quantitativeNeume'] not in ('Cross', 'VareiaDotted', 'Breath') and e.get('_ln') and tuple(e['_ln']) == (pg, ly)]
                    if not ns: continue
                    n = min([e for e in ns if e['_x'] > x-12] or ns[-1:], key=lambda e: e['_x'])
                    n.setdefault('annotations', []).append({'elementType': 'Annotation', 'x': round((x-n['_x'] if t == ']' else min(0, x-n['_x']))*1.59), 'y': MARKY+(2 if t in '[]' else 0)-(12 if (pg, x) in ((85, 250),) and 'ΜΟΝ' in t else 0), 'text': '<p class="neanes-paragraph-style-annotation"><span style="color:#ff0000;%s">%s</span></p>' % ('font-size:14px;' if t in ('ΜΟΝΩΔΙΑ', 'Ο ΧΟΡΟΣ') else 'font-size:36px;' if t in '[]' else '', t)})      # long labels a little smaller: they stand between two ison letters
            print('==', o['file']); bad = C.check(els_by); report.append((o['file'], len(secs), bad))
            cur = None   # 2015-12-20: a hand-set martyria takes the scale of the mode it stands in (diatonic in Agia, soft chromatic in 2nd / pl. 2nd)
            for si2, sec in enumerate(secs):
                cur = sec.get('modeKey', cur)
                sc = MK.get(str(cur), {}).get('scale')
                for e in els_by[si2]:
                    if e['elementType'] == 'Martyria' and e.get('auto') is False and not e.pop('_hand', None) and sc in ('Diatonic', 'SoftChromatic'): e['scale'] = sc
        else: report.append((o['file'], 0, 0))
        # assemble
        els = []; si = 0
        def brk():
            if els and els[-1]['elementType'] not in ('TextBox', 'ModeKey', 'RichTextBox') and not els[-1].get('alignRight'):
                els[-1]['lineBreak'] = True; els[-1]['lineBreakType'] = 'Left'
        for b in blocks:
            if b[0] == 'title':
                brk(); t = copy.deepcopy(TITLE); t['content'] = b[1]; els.append(t)
            elif b[0] == 'text':
                paras = T.paragraphs(doc, b[1], b[2], keep=lambda pn, l: (l['size'] > 21 or is_textline(pn, l) or all(s['red'] for s in l['segs'])) and not ismode(ltext(l)))
                if not paras: continue
                brk()
                for p in paras:          # one box per paragraph, so the text can flow over pages
                    r = copy.deepcopy(RICH); r['content'] = T.to_html([p])
                    n = len(''.join(s['text'] for s in p['segs'])); big = max(s['size'] for s in p['segs']) > 24
                    r['height'] = (48 if big else 34) * max(1, -(-n // (40 if big else 62))) + 4
                    els.append(r)
            else:
                sec = secs[si]; body = copy.deepcopy(els_by[si]); si += 1
                if not any(e['elementType'] in ('Note', 'Martyria') for e in body): continue      # 2021-02-21: only the lyric tail of the piece before, no heading of its own
                brk()
                if sec.get('modeKey') and (b[1].get('modeKey') or not any(e['elementType'] == 'ModeKey' for e in els)):
                    els.append(copy.deepcopy(MK[str(sec['modeKey'])]))
                    if 'headerHeight' in sec:      # 2021-01-03 p165: tempo sign on the heading line
                        hy = max([m[1]+1 for m in modes if m[0] == sec['start'][0] and m[1] <= sec['start'][1]+3], default=sec['start'][1])      # the heading itself, when a rubric stands beside it
                        tg = [c for c in C.comps if c['g'].get('role') == 'TEMPO' and c['page'] == sec['start'][0] and -46 < c['cy']-hy < 11 and not any(m['g'].get('mart') and m['page'] == c['page'] and 4 < m['cy']-c['cy'] < 24 and min(m['x1'], c['x1'])-max(m['x0'], c['x0']) > 0 for m in C.comps)]      # 2015-10-25 p44: that sign stands over a martyria of the first line
                        if tg: els[-1].update(tempo=tg[0]['g']['tempo'], bpm=C.BPM[tg[0]['g']['tempo']], tempoAlignRight=tg[0]['x0'] > 350)
                for e in body:
                    if '_ln' in e: e['_keep_ln'] = list(e['_ln'])
                    for k in ('_ln', '_mg', '_x', '_low', '_start', '_hand'): e.pop(k, None)
                    if '_ann' in e:
                        e['annotations'] = [{'elementType': 'Annotation', 'x': 0, 'y': 79,
                                             'text': '<p class="neanes-paragraph-style-annotation">%s</p>' % e.pop('_ann')}]
                for j, e in enumerate(body):
                    if e['elementType'] == 'DropCap' and e.pop('_mid', None): continue
                    if e['elementType'] == 'DropCap' and j > 0 and body[j-1]['elementType'] != 'ModeKey' and not body[j-1].get('alignRight'):
                        body[j-1]['lineBreak'] = True; body[j-1]['lineBreakType'] = 'Left'
                els += body
        els.append({'elementType': 'Empty'})
        for k, e in enumerate(els): e['id'] = k+1
        side = [[k, *e.pop('_keep_ln')] for k, e in enumerate(els) if '_keep_ln' in e]
        os.makedirs(os.path.join(P['work'], 'lines'), exist_ok=True)
        json.dump(side, open(os.path.join(P['work'], 'lines', o['file']+'.json'), 'w'))
        if P.get('pageSetup'): pass
        d = {k: copy.deepcopy(tpl[k]) for k in ('version', 'appVersion', 'pageSetup', 'paragraphStyles', 'headers', 'footers') if k in tpl}
        d['pageSetup']['alignIsonIndicators'] = True
        d['pageSetup']['dropCapDefaultFontFamily'] = 'MgAgiaSofiaFixedSlav'   # rule 12/12: drop caps in Agia Sofia
        d['pageSetup'].update(P.get('pageSetup', {}))
        d['pageSetup'].update(P.get('filePageSetup', {}).get(o['file'][:2], {}))   # 2021-01-10: one file with its own spacing
        d['staff'] = {'elements': els, 'lyrics': {'text': ''}}
        json.dump(d, open(os.path.join(P['outdir'], o['file']), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(o['file'], len(els), 'elements', [b[0] for b in blocks].count('music'), 'music', [b[0] for b in blocks].count('text'), 'text')
    print('\nREPORT (file, music parts, martyria mismatches)')
    for r in report: print(' ', r)

if __name__ == '__main__':
    main(sys.argv[1])
