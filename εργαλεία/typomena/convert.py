#!/usr/bin/env python3
"""PDF (Byzantine notation, image-glyph neumes) -> Neanes element lists.
usage: convert.py CONFIG.json        (needs WORK/imgs.json + WORK/items.json from extract.py)
writes WORK/els.json {section_index: [elements]}, WORK/log.json, WORK/unknown.json
and prints a martyria check (computed pitch vs. the book's martyria) per section."""
import json, sys, copy
from collections import defaultdict, Counter
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
CFG = json.load(open(sys.argv[1])) if __name__ == '__main__' else None
INK = 0.34          # glyph ink occupies the top 34% of the image bbox in these PDFs
BASES = {'A','O','I','P','E','H','K2','HAM','Et','X','VD','BR'}
ISON = {'Π':'Ison.Pa','Β':'Ison.Vou','Γ':'Ison.Ga','Δ':'Ison.Thi','Κ':'Ison.Ke','Ζ':'Ison.Zo','Ν':'Ison.Ni','Μ':'Ison.Unison'}
NAMES = ['Ni','Pa','Vou','Ga','Thi','Ke','Zo']
# martyria glyph-name groups -> note (book's martyria = note sign + root sign glyphs)
GM = {('g19','g41'):'Pa',('g41',):'Ga',('g61','g66','g93'):'Ni',('g64','g93'):'Ga',('g93',):'Ga',('g61','g63','g66'):'Ni',('g55','g63','g66'):'Zo',('g64',):'Ga',('g63','g64'):'Ga',('g63',):'Ga',('g41','g64'):'Ga',('g64','g79'):'Ga',('g79',):'Ga',  # Γα martyria: the Γ letter is image g64 (skipped)
      ('g24','g32'):'Thi',('g32','g36'):'Vou',('g32','g61'):'Ni',('g32','g55','g66'):'Zo',('g19','g20'):'Pa',('g24','g29'):'Thi',
      ('g68','g69'):'Ke',('g55','g56'):'Zo',('g55',):'Zo',('g55','g66'):'Zo',('g19','g20','g66'):'Pa',('g41','g61'):'Ni',
      ('g24','g41'):'Thi',('g36','g38'):'Vou',('g24','g47'):'Thi',('g36',):'Vou',('g36','g38','g66'):'Vou',
      ('g47','g68'):'Ke',('g32','g68'):'Ke',('g20','g68'):'Ke',('g19','g66'):'Pa',('g19','g66','g79'):'Pa',('g19','g79'):'Pa',('g29',):'Thi',('g61','g66'):'Ni',('g19','g47'):'Pa',('g36','g47'):'Vou',('g24','g79'):'Thi',('g68','g79'):'Ke',('g20','g24'):'Thi',('g19','g66','g69'):'Pa',('g29','g61','g66'):'Ni',('g19','g32','g66'):'Pa',('g61','g66','g79'):'Ni',('g47','g61'):'Ni',('g24','g69'):'Thi',
      ('g29','g61'):'Ni',('g38','g55','g66'):'Zo',('g47','g55','g66'):'Zo',   # 2015-12-20
      ('g19','g69'):'Pa',('g20','g61'):'Ni',   # 2015-12-27
      ('g19','g32'):'Pa',('g32','g64'):'Ga',   # 2021-01-03 pp.75-91: slow Καταβασίες
      ('g38','g68'):'Ke',('g29','g64'):'Ga',('g61','g79'):'Ni',('g19','g29','g66'):'Pa',
      ('g68','g93'):'Ke',('g32','g61','g66'):'Ni',('g47','g64'):'Ga',('g36','g79'):'Vou',('g36','g66','g69'):'Vou',('g36','g69'):'Vou',('g29','g68'):'Ke',
      ('g61',): 'Ni', ('g19', 'g47', 'g66'): 'Pa', ('g36', 'g63'): 'Vou', ('g24','g63'):'Thi',('g20','g36'):'Vou'}   # 2021-01-17   # 2021-01-10   # 2015-06-21
STEPS = {'Ison':[0],'Oligon':[1],'Petasti':[1],'PetastiWithIson':[0],'PetastiPlusOligon':[2],'PetastiPlusKentimaAbove':[3],
 'PetastiPlusHypsiliRight':[4],'PetastiPlusHypsiliLeft':[5],'OligonPlusKentimaBelow':[2],'OligonPlusKentimaAbove':[3],
 'OligonPlusHypsiliRight':[4],'OligonPlusHypsiliLeft':[5],'Apostrophos':[-1],'Elaphron':[-2],'ElaphronPlusApostrophos':[-3],
 'Hamili':[-4],'HamiliPlusApostrophos':[-5],'HamiliPlusElaphron':[-6],'HamiliPlusElaphronPlusApostrophos':[-7],'PetastiPlusApostrophos':[-1],'PetastiPlusElaphron':[-2],'OligonPlusKentemata':[1,1],'KentemataPlusOligon':[1,1],
 'OligonPlusIsonPlusKentemata':[0,1],'OligonPlusApostrophosPlusKentemata':[-1,1],'OligonPlusHyporoePlusKentemata':[-1,-1,1],
 'OligonPlusElaphronPlusKentemata':[-2,1],'OligonPlusElaphronPlusApostrophosPlusKentemata':[-3,1],'OligonPlusHamiliPlusKentemata':[-4,1],
 'RunningElaphron':[-1,-1],'Hyporoe':[-1,-1],'PetastiPlusRunningElaphron':[-1,-1],'PetastiPlusHyporoe':[-1,-1],'OligonPlusIson':[0],
 'OligonPlusApostrophos':[-1],'OligonPlusElaphron':[-2],'OligonPlusHyporoe':[-1,-1],'OligonPlusElaphronPlusApostrophos':[-3],
 'OligonPlusHamili':[-4],'Kentemata':[1],'DoubleApostrophos':[-1,-1],'OligonPlusRunningElaphronPlusKentemata':[-1,-1,1],
 'IsonPlusApostrophos':[0,-1],'PetastiPlusDoubleHypsili':[8],'PetastiKentimaDoubleYpsiliRight':[10],'PetastiKentimaDoubleYpsiliLeft':[11],'PetastiPlusHypsiliPlusKentimaHorizontal':[6],'PetastiPlusHypsiliPlusKentimaVertical':[7],'OligonKentimataDoubleYpsili':[9],'OligonPlusDoubleHypsili':[8],'OligonPlusKentima':[2],'OligonPlusHypsiliPlusKentimaHorizontal':[6],'OligonPlusHypsiliPlusKentimaVertical':[7],'OligonPlusKentemataPlusHypsiliRight':[5],'PetastiPlusElaphronPlusApostrophos':[-3],'OligonPlusKentemataPlusHypsiliLeft':[6],'OligonKentimaMiddleKentimata':[2,1],'Cross':[],'VareiaDotted':[],'Breath':[]}
# primary component (Neanes neumeComponents) of compounds that can carry two gorgons
PRIMARY = {'OligonPlusKentemata':'K2','KentemataPlusOligon':'O','OligonPlusIsonPlusKentemata':'K2','OligonPlusApostrophosPlusKentemata':'K2',
 'OligonPlusHyporoePlusKentemata':'K2','OligonPlusElaphronPlusKentemata':'K2','OligonPlusElaphronPlusApostrophosPlusKentemata':'K2',
 'OligonPlusHamiliPlusKentemata':'K2','RunningElaphron':'E','PetastiPlusRunningElaphron':'P','OligonPlusRunningElaphronPlusKentemata':'K2'}
DROPCAP = {'elementType':'DropCap','content':'Α','fontFamily':'MgAgiaSofiaFixedSlav',   # rule 12/12: drop caps in Agia Sofia
          'fontSize':80,'fontSubfamily':'Regular','strokeWidth':0,'color':'#FF0000','useDefaultStyle':True,'lineSpan':1}
GREEK_V = set('αεηιουωάέήίόύώ'); DIPH = ['αι','ει','οι','υι','αυ','ευ','ου','ηυ']
CLUST = ('στ','πτ','κτ','θρ','τρ','κρ','πρ','γρ','δρ','βρ','φρ','χρ','σκ','σπ','γλ','κλ','πλ','σθ','φθ','χθ','μν','γν')
log = []
BPM = {'VerySlow': 40, 'Slower': 56, 'Slow': 80, 'Moderate': 100, 'Medium': 130, 'Quick': 168, 'Quicker': 208, 'VeryQuick': 250}

LYRFIX = {'v':'ᾳ','g':'ῃ','>':'ῳ','R':'ῃ','z':'ᾳ','l':'ῳ','a':'ῳ','s':'ᾳ','!':'ῃ','K':'Κ','\u2126':'Ω'}   # legacy codes of BKLogosPol inside the lyrics; they change per PDF (2015-12-27: v g >, 2015-12-20: z R l)

MARKTXT = set()
def load(cfg):
    global G, comps, lyr, small, drops, rubr, SECT
    W = cfg['work'].rstrip('/') + '/'
    G = json.load(open(cfg.get('glyphs', HERE + '/glyphs.json')))
    imgs = json.load(open(W+'imgs.json')); items = json.load(open(W+'items.json'))
    T = cfg.get('text', {})
    lf = T.get('lyricFontPrefix', 'BKLogos'); ls = T.get('lyricSize', 20.0)
    comps = []
    for o in imgs:
        g = G.get(o['id'])
        if g is None:
            log.append(('unknown', o['id'], o['page'], round(o['x0']), round(o['y0']))); continue
        if g.get('skip'): continue
        h = o['y1']-o['y0']
        comps.append(dict(k=g['n'], g=g, page=o['page'], x0=o['x0'], x1=o['x1'], y0=o['y0'], y1=o['y0']+h*INK,
                          cx=(o['x0']+o['x1'])/2, cy=o['y0']+h*INK/2))
    txt = [t for t in items if t['kind'] == 'txt']
    lyr = [t for t in txt if t['size'] == ls and t['font'].startswith(lf)]
    fx = {**LYRFIX, **cfg.get('lyrfix', {})}      # plan key 'lyrfix': codes of this PDF only (2021-01-03: ` r -)
    for t in lyr: t['c'] = fx.get(t['c'], t['c'])
    for t in lyr: t['c'] = t['c'].replace('∆', 'Δ')   # the font's increment sign stands for the Greek capital delta
    small = [t for t in txt if t['size'] in tuple(T.get('isonSizes', [8.0, 9.0]))]
    drops = [t for t in txt if t['size'] in tuple(T.get('dropCapSizes', [38.0, 40.0])) and t['c'].strip()]   # 2016-12-25: a blank follows some drop caps
    rubr = [t for t in txt if t['size'] == T.get('rubricSize', 24.0) and t['c'] == 'ρ']
    SECT = cfg['sections']
    global RUBRICS
    RUBRICS = cfg.get('rubrics')   # [{page,y,x,text,inline}] red rubrics in the music; None = old auto 'τὸ τρίτο' detection

def insec(p, y, s):
    return (p, y) > (s['start'][0], s['start'][1]+15) and (p, y) < tuple(s['end'])

def syllabify(w, n):
    if n <= 1: return [w]
    i = 0; nuc = []
    while i < len(w):
        if w[i].lower() in GREEK_V:
            if w[i:i+2].lower() in DIPH: nuc.append((i, i+2)); i += 2
            else: nuc.append((i, i+1)); i += 1
        else: i += 1
    if len(nuc) < n: return [w]+['']*(n-1)
    cuts = []
    for a, b in zip(nuc, nuc[1:]):
        cons = b[0]-a[1]
        if cons <= 1: cuts.append(a[1])
        else: cuts.append(b[0]-1 if w[b[0]-2:b[0]].lower() not in CLUST else b[0]-2)
    if len(cuts) > n-1:
        sel = [cuts[round(j*(len(cuts)-1)/(n-2))] for j in range(n-1)] if n > 2 else [cuts[len(cuts)//2]]
        cuts = sorted(set(sel))
    parts = []; prev = 0
    for c in cuts: parts.append(w[prev:c]); prev = c
    parts.append(w[prev:])
    while len(parts) < n: parts.append('')
    return parts

def chunks_of(chars):
    ch = sorted((x0, x1, c.replace('µ', 'μ')) for x0, x1, c in chars if c.strip())
    out = []
    for x0, x1, c in ch:
        if out and x0-out[-1][1] < 2.2: out[-1] = [out[-1][0], max(x1, out[-1][1]), out[-1][2]+c]
        else: out.append([x0, x1, c])
    return out

def build(si):
    S = SECT[si]; L = defaultdict(list)
    for t in lyr:
        p = t['page']; y = t['bbox'][1]
        if insec(p, y, S): L[(p, round(y))].append(t)
    for c in comps:               # lines whose syllables are all lyric images (e.g. 'ου') still are lines
        if 'lyric' in c['g'] and insec(c['page'], c['y0']-8, S) and \
                not any(k[0] == c['page'] and abs(k[1]-(c['y0']-8)) < 10 for k in L):
            L[(c['page'], round(c['y0']-8))].append({'page': c['page'], 'c': '', 'bbox': [c['x0'], c['y0']-8, c['x1'], c['y0']]})
    lines = []
    for k in sorted(L):
        if lines and lines[-1]['page'] == k[0] and abs(lines[-1]['y']-k[1]) < 6: lines[-1]['chars'] += L[k]
        else: lines.append(dict(page=k[0], y=k[1], chars=list(L[k])))
    m2 = []                       # a second lyric row 6-30pt below = alternate text (annotation)
    for ln in lines:
        if m2 and m2[-1]['page'] == ln['page'] and 6 <= ln['y']-m2[-1]['y'] < 30:
            if (ln['page'], ''.join(t['c'] for t in sorted(ln['chars'], key=lambda t: t['bbox'][0])).replace(' ', '')) not in MARKTXT: m2[-1]['row2'] = ln      # small red marks (*, Σιγά) are set by the plan's marks, not as a second text
            continue
        m2.append(ln)
    lines = m2
    # neume rows without any lyrics (e.g. a melisma wrapped onto its own line) still are lines
    def covered(c): return any(l['page'] == c['page'] and l['y']-35 < c['cy'] < l['y']+12 for l in lines)
    offs = [l['y']-c['cy'] for l in lines for c in comps if c['page'] == l['page'] and c['g'].get('role') in BASES and l['y']-62 < c['cy'] < l['y']+12]
    off = sorted(offs)[len(offs)//2] if offs else 30
    orphan = sorted([c for c in comps if c['g'].get('role') in BASES and insec(c['page'], c['cy']+off, S) and not covered(c)], key=lambda c: (c['page'], c['cy']))
    for c in orphan:
        if not covered(c):
            lines.append(dict(page=c['page'], y=round(c['cy']+off), chars=[])); lines.sort(key=lambda l: (l['page'], l['y']))
    # 2021-02-21 p104: a line ends on the page before and its martyria stands alone at the top of the next page (beside «(δίς)»)
    for q in sorted({l['page'] for l in lines}):
        pv = [l for l in lines if l['page'] == q-1]; fy = min(l['y'] for l in lines if l['page'] == q)
        if not pv: continue
        top = [c for c in comps if c['page'] == q and c['g'].get('mart') and c['cy'] < fy-off-30 and c['x0'] > 400]
        if top and not any(c['page'] == q-1 and c['g'].get('mart') and c['x0'] > min(t['x0'] for t in top)-8 and abs(c['cy']-(pv[-1]['y']-off)) < 25 for c in comps):
            d = max(l['y'] for l in pv)-off-sum(c['cy'] for c in top)/len(top)
            for c in top: c['page'] = q-1; c['y0'] += d; c['y1'] += d; c['cy'] += d
            log.append(('martyria moved to page before', q))
    for li, ln in enumerate(lines):
        p = ln['page']; y = ln['y']
        if 'row2' in ln:
            ln['chunks2'] = chunks_of([(t['bbox'][0], t['bbox'][2], t['c']) for t in ln['row2']['chars']])
        cs = [c for c in comps if c['page'] == p and y-62 < c['cy'] < y+12 and not c['g'].get('mart')]
        # a base neume that also fits a lyric-less row nearer to it belongs to that row
        cs = [c for c in cs if not (c['g'].get('role') in BASES and any(l is not ln and not l['chars'] and l['page'] == p and abs(c['cy']-(l['y']-off)) < abs(c['cy']-(y-off)) for l in lines))]
        # martyria parts can sit down at lyric level: give each to the line it is nearest to
        def mtarget(c):
            up = [l for l in lines if l['page'] == p and l['y']+12 < c['cy']]
            lo = [l for l in lines if l['page'] == p and l['y']+12 >= c['cy']]
            if up and lo and c['cy'] > max(l['y'] for l in up)+30 and c['cy'] < min(l['y'] for l in lo)-off-8:
                # rule: a martyria printed in the gap under a line's end (above the next line's neumes) closes the line above
                tgt = max(up, key=lambda l: l['y'])
            else:
                near = [l for l in lines if l['page'] == p and l['y']-62 < c['cy'] < l['y']+24]
                if not near: return None
                tgt = min(near, key=lambda l: abs(c['cy']-(l['y']-14 if l['chars'] else l['y']-off)))
            return tgt
        for c in comps:
            if c['page'] == p and c['g'].get('mart') and y-62 < c['cy'] < y+60 and (p, c['y0']) > (S['start'][0], S['start'][1]+10):   # parts hanging from the previous section's last line stay there
                ref = c
                if c['k'] == 'g66':   # the small accent stroke follows the martyria letter it belongs to
                    sib = [d for d in comps if d is not c and d['page'] == p and d['g'].get('mart') and d['k'] != 'g66' and abs(d['cx']-c['cx']) < 15 and abs(d['cy']-c['cy']) < 30]
                    if sib: ref = min(sib, key=lambda d: abs(d['cy']-c['cy']))
                tgt = mtarget(ref)
                if tgt is not None and tgt['y'] == y: cs.append(c)
        hdr = S.get('headerHeight', -999)   # optional: skip glyphs of a mode-key line that sits close above the first music line
        cs = [c for c in cs if (p, c['cy']) > (S['start'][0], S['start'][1]+hdr)]
        lyimg = [c for c in comps if c['page'] == p and 'lyric' in c['g'] and abs(c['y0']-(y+8)) < 10]
        cs = [c for c in cs if 'lyric' not in c['g']]
        prevy = lines[li-1]['y'] if li > 0 and lines[li-1]['page'] == p else -1e9
        cs = [c for c in cs if c['cy'] > prevy+12]
        if any(h[0] == p and y < h[1] for h in HEADS):      # 2021-03-07 p62: a mode heading beside the end of the line: its fthora is not the martyria's
            e = max((c['x1'] for c in cs if c['g'].get('role') in BASES or c['g'].get('mart')), default=1e9)
            hd = [c for c in cs if 'fthora' in c['g'] and c['x0'] > e+25 and any(h[0] == p and h[1]-36 < c['cy'] < h[1]+3 for h in HEADS)]
            if hd: log.append(('heading fthora left out', p, y)); cs = [c for c in cs if not any(c is d for d in hd)]
        ln['comps'] = sorted(cs, key=lambda c: c['x0'])
        ln['chunks'] = chunks_of([(t['bbox'][0], t['bbox'][2], t['c']) for t in ln['chars']] +
                                 [(c['x0'], c['x1'], c['g']['lyric']) for c in lyimg])
        ln['small'] = [t for t in small if t['page'] == p and y-75 < t['bbox'][1] < y-25]
        ln['drop'] = [t for t in drops if t['page'] == p and abs(t['bbox'][1]-(y-30)) < 40]
    return lines

def ov(a, b, tol=0.5): return min(a['x1'], b['x1'])-max(a['x0'], b['x0']) > -tol

def cluster(ln):
    cs = []
    for c in ln['comps']:
        g = c['g']
        c['r'] = 'M' if g.get('mart') else ('F' if 'fthora' in g else g.get('role'))
        if c['r'] is None: log.append(('norole', c['k'], c['page'])); continue
        cs.append(c)
    for b in cs:                  # a breath drawn over a running elaphron (2015-04-05 p121) stands before its apostrophos
        if b['r'] == 'BR':
            e = [c for c in cs if c['r'] == 'E' and c['x0'] < b['x0'] and b['x1'] < c['x1']]
            a = [c for c in cs if e and c['r'] == 'A' and 0 <= e[0]['x0']-c['x1'] < 3]
            if a: b['x0'], b['x1'] = a[0]['x0']-3, a[0]['x0']-.1
    items = [dict(kind='M' if c['r'] == 'M' else 'N', comps=[c], x0=c['x0'], x1=c['x1']) for c in cs if c['r'] in BASES or c['r'] == 'M']
    # 2015-06-21 pp.131,132: apostrophos + elaphron touching each other over a petasti = petasti + running elaphron,
    # also when the apostrophos reaches back over the oligon before it
    for pg in [g for g in items if g['comps'][0]['r'] == 'P']:
        pc = pg['comps'][0]
        el = [g for g in items if len(g['comps']) == 1 and g['comps'][0]['r'] == 'E' and g['comps'][0]['cy'] < pc['cy']-1 and min(g['x1'], pc['x1'])-max(g['x0'], pc['x0']) > 0.5*(pc['x1']-pc['x0'])]
        if not el: continue
        ap = [g for g in items if len(g['comps']) == 1 and g['comps'][0]['r'] == 'A' and g['x0'] < el[0]['x0'] and -4 < el[0]['x0']-g['x1'] < 3 and g['comps'][0]['cy'] < pc['cy']-1]
        if not ap: continue
        pg['comps'] += ap[0]['comps']+el[0]['comps']; pg['x1'] = max(pg['x1'], el[0]['x1']); pg['_run'] = True
        items = [g for g in items if g is not ap[0] and g is not el[0]]
    items.sort(key=lambda g: g['x0']); merged = []
    for g in items:
        if merged:
            h = merged[-1]; b = g['comps'][0]
            if h['kind'] == g['kind'] == 'M' and g['x0'] < h['x1']+4:          # martyria parts
                h['comps'] += g['comps']; h['x1'] = max(h['x1'], g['x1']); continue
            if h['kind'] == 'N' and g['kind'] == 'N':                         # stacked compound bases
                ra = {x['r'] for x in h['comps']}
                ovl = min(h['x1'], g['x1'])-max(h['x0'], g['x0']); w = min(h['x1']-h['x0'], g['x1']-g['x0'])
                if ovl > 0.45*w and not ({'X', 'VD', 'BR'} & (ra | {b['r']})):
                    h['comps'] += g['comps']; h['x0'] = min(h['x0'], g['x0']); h['x1'] = max(h['x1'], g['x1']); continue
        merged.append(g)
    changed = True                # apostrophos/elaphron sitting above a petasti joins it
    while changed:
        changed = False
        for g in merged:
            if g['kind'] != 'N' or not any(x['r'] == 'P' for x in g['comps']): continue
            pc = [x for x in g['comps'] if x['r'] == 'P'][0]
            for hj, h in enumerate(merged):
                if h is g or h['kind'] != 'N' or len(h['comps']) != 1 or h['comps'][0]['r'] not in ('A', 'E'): continue
                c0 = h['comps'][0]
                if min(c0['x1'], pc['x1'])-max(c0['x0'], pc['x0']) > 1 and c0['cy'] < pc['cy']-1:
                    g['comps'] += h['comps']; g['x0'] = min(g['x0'], h['x0']); g['x1'] = max(g['x1'], h['x1'])
                    if h.get('mods'): g.setdefault('mods', []).extend(h['mods'])
                    merged.pop(hj); changed = True; break
            if changed: break
    for c in cs:                  # attach modifiers
        if c['r'] in BASES or c['r'] in ('M', 'BAR', 'TEMPO', 'THES'): continue
        best = None; bd = 1e9
        for g in merged:
            if c['r'] == 'V':     # vareia -> next base to its right
                if g['kind'] == 'N' and g['x0'] > c['x0']+3:
                    d = g['x0']-c['x1']
                    if d < bd: best, bd = g, d
                continue
            if g['kind'] == 'M' and c['g'].get('fthora') == 'DiatonicVou' and c['cx'] > g['x1'] and not any(x['k'] == 'g36' for x in g['comps']): continue   # 2021-01-24 p148: Vou fthora right after a Δι martyria is of the next neume (Vou)
            if c['r'] in ('F', 'FLAT', 'SHARP4') and g['kind'] == 'M' and ov(c, g, 2) and not (c['g'].get('fthora') == 'DiatonicZo' and not any(x['k'] == 'g55' for x in g['comps'])) and not (c['r'] == 'SHARP4' and c['cy'] > min(x['cy'] for x in g['comps'])):    # 2016-12-25 p121: a sharp beside a martyria is of the next neume
                if c['r'] in ('FLAT', 'SHARP4'):   # g43 is a double sharp on notes (2026-12-18) but a fthora over a martyria   # on a martyria the flat-shaped signs are fthoras
                    c['r'] = 'F'; c['g'] = dict(c['g'], fthora={'g28': 'DiatonicPa', 'g43': 'SoftChromaticPa'}.get(c['k'], 'DiatonicPa'))
                best = g; bd = -1; break
            if g['kind'] == 'N' and c['r'] in ('G', 'ARG', 'GD', 'FLAT', 'SHARP', 'SHARP4', 'F') and all(x['r'] in ('X', 'VD', 'BR') for x in g['comps']) and not (c['r'] in ('G', 'ARG') and g['comps'][0]['r'] == 'VD'): continue   # 2015-07-05 p85: a flat or gorgon dot near a cross / dotted vareia is of the neume beside it; a gorgon over the dot of the vareia stays there (2015-05-24 p107)
            ovl = min(c['x1'], g['x1'])-max(c['x0'], g['x0'])
            d = -ovl if ovl > 0 else abs(c['cx']-(g['x0']+g['x1'])/2)
            if c['r'] == 'K1' and g['kind'] == 'N':
                if not any(x['r'] in ('O', 'P') for x in g['comps']): d += 40
                elif ovl <= 0: d = min(abs(c['x0']-g['x1']), abs(g['x0']-c['x1']))
            if g['kind'] == 'M' and c['r'] != 'F': d += 50
            if g['kind'] == 'M' and c['g'].get('fthora') == 'DiatonicZo' and not any(x['k'] == 'g55' for x in g['comps']): d += 50   # 2021-01-10 p132: a Zo fthora beside a martyria of another note is of the next neume
            if d < bd: best, bd = g, d
        if c['r'] == 'FLAT':      # a flat under the apostrophos of a petasti + running elaphron belongs to that neume (2015-12-20 pp.80,136)
            rn = [g for g in merged if g.get('_run') and any(a['r'] == 'A' and a['x0']-1 <= c['cx'] <= a['x1']+1 and a['cy'] < c['cy'] for a in g['comps'])]
            if rn: best = rn[0]
        # rule: yfen, connecting heteron, homalon, digorgon/trigorgon belong to the character where they START (the preceding one)
        if c['r'] in ('YFEN', 'YFENB', 'HET', 'HOM', 'DG', 'TG'):
            sx = c['x0']
            if c['r'] in ('DG', 'TG'):  # dotted digorgon: keep its dot with it
                dots = [d for d in cs if d['r'] == 'GD' and d['cx'] < c['x0']+3 and c['x0']-d['x1'] < 6 and abs(d['cy']-c['cy']) < 8]
                if dots: c['_dots'] = dots   # the dot goes with the digorgon; the digorgon's own start decides the note
            cand = [g for g in merged if g['kind'] == 'N' and g['x0'] <= sx+3]
            if cand: best = max(cand, key=lambda g: g['x0'])
            if c['r'] == 'HOM' and best is not None and any(m['r'] == 'PSI' for m in best.get('mods', [])):   # 2016-12-25 p106: a homalon cannot start on a neume that has a psifiston
                nh = [g for g in merged if g['kind'] == 'N' and sx+3 < g['x0'] <= sx+10]
                if nh: best = nh[0]
        if c['r'] == 'G' and best is not None and [x['r'] for x in best['comps']] == ['H']:
            prv = [g for g in merged if g['kind'] == 'N' and g['x1'] <= best['x0']+1 and best['x0']-g['x1'] < 6]
            if prv:
                p0 = max(prv, key=lambda g: g['x1'])
                if [x['r'] for x in p0['comps']] == ['H'] and not any(m['r'] in ('G', 'DG', 'TG') for m in p0.get('mods', [])) \
                        and not any(o['r'] == 'G' and o is not c and ov(o, p0, 0) for o in cs):
                    best = p0
        if c['r'] == 'K1' and not any(x['r'] == 'P' and x['x0'] < c['x0'] and c['x1'] < x['x1'] for x in cs):        # kentima right after an oligon-with-kentemata belongs to it (not one drawn over the petasti beside it, 2015-04-12 p121)
            for g in merged:
                if g['kind'] == 'N' and any(x['r'] == 'O' for x in g['comps']) and (
                        any(x['r'] == 'K2' for x in g['comps']) or any(m['r'] == 'K2' for m in g.get('mods', [])) or
                        any(m2['r'] == 'K2' and m2['x0'] > g['x0'] and m2['x1'] < g['x1']+3 for m2 in cs)) and 0 <= c['cx']-g['x1']+3 <= 14:
                    best = g
        if c['r'] == 'K1' and not any(min(c['x1'], g['x1'])-max(c['x0'], g['x0']) > 0.5*(c['x1']-c['x0']) for g in merged if g['kind'] == 'N'):   # 2015-12-20 p132: touching the next neume's box is not on it
            # rule: a free kentima right after a plain oligon belongs to that oligon (OligonPlusKentima)
            prv = [g for g in merged if g['kind'] == 'N' and [x['r'] for x in g['comps']] == ['O'] and -3 <= c['x0']-g['x1'] <= 12]
            if prv and not any(m2['r'] == 'K2' and ov(m2, prv[0], 0) for m2 in cs): best = max(prv, key=lambda g: g['x1'])
        if c['r'] == 'Asub':      # an apostrophos just left of an oligon+elaphron belongs to it (running elaphron)
            nx = [g for g in merged if g['kind'] == 'N' and any(x['r'] == 'Et' for x in g['comps']) and -3 <= g['x0']-c['x1'] <= 6]
            if nx: best = nx[0]
        if best is None: log.append(('orphan', c['k'], c['page'])); continue
        best.setdefault('mods', []).append(c)
        for d in c.get('_dots', []):
            d['_moved'] = True
            for g in merged:
                if d in g.get('mods', []) and g is not best: g['mods'].remove(d)
            if d not in best['mods']: best['mods'].append(d)
    for c in cs:
        if c['r'] == 'BAR':
            nxt = [g for g in merged if g['x0'] >= c['x0']-1]
            bs = [x['cy'] for x in cs if x['r'] in BASES]
            raised = bool(bs) and c['cy'] - sorted(bs)[len(bs)//2] < -6   # rule: a bar drawn high = MeasureBarTopAbove
            # 2015-06-21, as in hand-made files (Υπερευλογημένη, 0201): a bar drawn high over a martyria, or over the left
            # end of a neume, belongs to that martyria / neume, not to the next one
            over = [g for g in merged if raised and g['x0']-1 <= c['cx'] <= (g['x1']+1 if g['kind'] == 'M' else g['x0']+0.4*(g['x1']-g['x0']))]
            if over: nxt = over[:1]
            if nxt:
                t = min(nxt, key=lambda g: g['x0']); t['barLeft'] = 'THES' if any(a['r'] == 'THES' and a['x0']-1 <= c['cx'] <= a['x1']+1 for a in cs) else True; t['barTop'] = raised; t['barShort'] = bool(c['g'].get('short'))   # rule: bar with a small arc = Theseos (2015-12-20 p124)
            else:
                prv = [g for g in merged if g['x1'] <= c['x1']+1]
                if prv: max(prv, key=lambda g: g['x1'])['barRight'] = 'THES' if any(a['r'] == 'THES' and a['x0']-1 <= c['cx'] <= a['x1']+1 for a in cs) else True
    res = []                      # apostrophos + elaphron adjacent = running elaphron
    for g in merged:
        if res and g['kind'] == 'N' and res[-1]['kind'] == 'N':
            h = res[-1]
            if [x['r'] for x in h['comps']] == ['A'] and [x['r'] for x in g['comps']] == ['E'] and g['x0']-h['x1'] < 3 \
                    and not any(m['r'] in ('KL', 'DOT', 'G') for m in h.get('mods', [])):
                g['comps'] = h['comps']+g['comps']; g['x0'] = h['x0']; g['mods'] = h.get('mods', [])+g.get('mods', [])
                if h.get('barLeft'): g['barLeft'] = h['barLeft']
                res[-1] = g; continue
        res.append(g)
    # rule: apostrophos + cross + elaphron close together = running elaphron with the cross on it (stavros)
    out = []; i = 0
    while i < len(res):
        if i+2 < len(res) and all(x['kind'] == 'N' for x in res[i:i+3]) and [x['r'] for x in res[i]['comps']] == ['A'] \
                and [x['r'] for x in res[i+1]['comps']] == ['X'] and [x['r'] for x in res[i+2]['comps']] == ['E'] \
                and res[i+2]['x0']-res[i]['x1'] < 14 and not res[i+2].get('barLeft') and not res[i+1].get('barLeft') \
                and not any(m['r'] in ('KL', 'DOT') for m in res[i].get('mods', [])):   # time on the apostrophos itself = two separate characters (150906 p46)
            a, x, e = res[i:i+3]
            e['comps'] = a['comps']+e['comps']; e['x0'] = a['x0']; e['mods'] = a.get('mods', [])+e.get('mods', []); e['stavros'] = True
            if a.get('barLeft'): e['barLeft'] = a['barLeft']; e['barTop'] = a.get('barTop')
            out.append(e); i += 3; continue
        out.append(res[i]); i += 1
    # rule: tempo (agogi) signs are always kept: over a martyria -> its tempo, otherwise a Tempo element
    for c in cs:
        if c['r'] != 'TEMPO': continue
        m = [g for g in out if g['kind'] == 'M' and ov(c, g, 2)]
        if m: m[0]['tempo'] = c['g']['tempo']; continue
        out.append(dict(kind='T', comps=[c], x0=c['x0'], x1=c['x1'], tempo=c['g']['tempo']))
    out.sort(key=lambda g: g['x0'])
    # 2015-03-15 p105: two flats at one oligon, the left one is the hyporoe's before it
    for a, b in zip(out, out[1:]):
        if a['kind'] == b['kind'] == 'N' and [x['r'] for x in b['comps']] == ['O'] and [x['r'] for x in a['comps']] == ['H'] and not any(m['r'] == 'FLAT' for m in a.get('mods', [])):
            fl = sorted((m for m in b.get('mods', []) if m['r'] == 'FLAT'), key=lambda m: m['x0'])
            if len(fl) == 2 and fl[0]['x0'] < b['x0']+2: b['mods'].remove(fl[0]); a.setdefault('mods', []).append(fl[0])
    return out

def hyR(g):
    hy = [c for c in g['comps']+g.get('mods', []) if c['r'] == 'Hy'][0]
    b = [c for c in g['comps'] if c['r'] in ('O', 'P')][0]
    return hy['cx'] > b['cx']

def hk_vertical(g, mods):    # hypsili + kentima: kentima under the hypsili = vertical (+7), beside it = horizontal (+6)
    hy = [c for c in g['comps']+mods if c['r'] == 'Hy'][0]; km = [m for m in mods if m['r'] == 'K1'][0]
    return min(hy['x1'], km['x1'])-max(hy['x0'], km['x0']) > 0

def neume(g):
    mods = g.get('mods', [])
    C = Counter([c['r'] for c in g['comps']]+[m['r'] for m in mods if m['r'] in ('Ot', 'It', 'Asub', 'Hy', 'K1')])
    def pos(m):
        mb = [c for c in g['comps'] if c['r'] in BASES]
        return 'top' if m['cy'] < sum(c['cy'] for c in mb)/len(mb)-1 else 'bottom'
    k2 = [m for m in mods if m['r'] == 'K2']+[c for c in g['comps'] if c['r'] == 'K2']
    if 'BR' in C: q = 'Breath'
    elif 'X' in C: q = 'Cross'
    elif 'VD' in C: q = 'VareiaDotted'
    elif 'P' in C:
        q = ('PetastiPlusRunningElaphron' if C['A'] and C['E'] else 'PetastiPlusOligon' if C['Ot'] else 'PetastiWithIson' if C['It']
             else 'PetastiPlusApostrophos' if C['A'] else 'PetastiPlusElaphronPlusApostrophos' if C['E'] and C['Asub'] else 'PetastiPlusElaphron' if C['E'] else 'PetastiPlusHyporoe' if C['H']
             else ('PetastiKentimaDoubleYpsiliLeft' if C['K1'] else 'PetastiPlusDoubleHypsili') if C['Hy'] >= 2   # 2016-12-25 pp.70,107
             else ('PetastiPlusHypsiliPlusKentimaVertical' if hk_vertical(g, mods) else 'PetastiPlusHypsiliPlusKentimaHorizontal') if C['Hy'] and C['K1']
             else ('PetastiPlusHypsiliRight' if hyR(g) else 'PetastiPlusHypsiliLeft') if C['Hy'] else 'PetastiPlusKentimaAbove' if C['K1'] else 'Petasti')
    elif 'Et' in C:
        asl = [m for m in g['comps']+mods if m['r'] == 'Asub']; et = [c for c in g['comps'] if c['r'] == 'Et'][0]
        if asl and C['K2'] and asl[0]['cx'] < et['x0']+2: q = 'OligonPlusRunningElaphronPlusKentemata'   # apostrophos before the elaphron = running
        else: q = ('OligonPlusElaphronPlusApostrophosPlusKentemata' if C['Asub'] and C['K2'] else 'OligonPlusElaphronPlusApostrophos' if C['Asub']
                 else 'OligonPlusElaphronPlusKentemata' if C['K2'] else 'OligonPlusElaphron')
    elif 'O' in C:
        o = [c for c in g['comps'] if c['r'] == 'O'][0]
        if C['It'] or C['I']: q = 'OligonPlusIsonPlusKentemata' if k2 else 'OligonPlusIson'   # rule: ison drawn on the oligon (oligon as support) = ison
        elif C['E'] and C['Asub']: q = 'OligonPlusElaphronPlusApostrophosPlusKentemata' if k2 else 'OligonPlusElaphronPlusApostrophos'   # elaphron with the apostrophos under it, on an oligon (2015-04-12 p84)
        elif C['A'] and C['E']: q = 'OligonPlusRunningElaphronPlusKentemata' if k2 else 'OligonPlusElaphronPlusApostrophos'
        elif C['A']: q = 'OligonPlusApostrophosPlusKentemata' if k2 else 'OligonPlusApostrophos'
        elif C['E']: q = 'OligonPlusElaphronPlusKentemata' if k2 else 'OligonPlusElaphron'
        elif C['H']: q = 'OligonPlusHyporoePlusKentemata' if k2 else 'OligonPlusHyporoe'
        elif C['HAM']: q = 'OligonPlusHamiliPlusKentemata' if k2 else 'OligonPlusHamili'
        elif C['Hy'] >= 2:        # rule: oligon + kentemata + double hypsili (up 9) / oligon + double hypsili (up 8)
            q = 'OligonKentimataDoubleYpsili' if k2 else 'OligonPlusDoubleHypsili'
        elif C['Hy'] and C['K1']:  # hypsili + kentima: kentima under the hypsili = vertical (+7), beside it = horizontal (+6)
            hy = [c for c in g['comps']+mods if c['r'] == 'Hy'][0]; km = [m for m in mods if m['r'] == 'K1'][0]
            q = 'OligonPlusHypsiliPlusKentimaVertical' if min(hy['x1'], km['x1'])-max(hy['x0'], km['x0']) > 0 else 'OligonPlusHypsiliPlusKentimaHorizontal'
        elif C['Hy'] and k2:      # 2015-12-20 p19: oligon + kentemata + one hypsili (+5 right / +6 left)
            q = 'OligonPlusKentemataPlusHypsiliRight' if hyR(g) else 'OligonPlusKentemataPlusHypsiliLeft'
        elif C['Hy']: q = 'OligonPlusHypsiliRight' if hyR(g) else 'OligonPlusHypsiliLeft'
        elif k2 and C['K1']: q = 'OligonKentimaMiddleKentimata'
        elif k2: q = 'OligonPlusKentemata' if k2[0]['cy'] < o['cy']-0.5 else 'KentemataPlusOligon'
        elif C['K1']:
            km = [m for m in mods if m['r'] == 'K1'][0]
            if km['x0'] > o['x1']-2: q = 'OligonPlusKentima'   # rule: kentima written after the oligon, before the next character
            else: q = 'OligonPlusKentimaAbove' if pos(km) == 'top' else 'OligonPlusKentimaBelow'
        else: q = 'Oligon'
    elif 'E' in C and 'HAM' not in C: q = 'ElaphronPlusApostrophos' if C['Asub'] else ('RunningElaphron' if C['A'] else 'Elaphron')
    elif 'HAM' in C:   # rule: hamili with apostrophos (down 5)
        q = ('HamiliPlusElaphronPlusApostrophos' if C['E'] and (C['A'] or C['Asub']) else 'HamiliPlusElaphron' if C['E'] else 'HamiliPlusApostrophos' if C['A'] or C['Asub'] else 'Hamili')   # 2015-12-27 p111: hamili over elaphron+apostrophos = down 7
    elif 'H' in C: q = 'Hyporoe'
    elif 'I' in C: q = 'IsonPlusApostrophos' if C['A'] else 'Ison'
    elif 'A' in C: q = 'DoubleApostrophos' if C['A'] >= 2 else 'Apostrophos'
    elif 'K2' in C: q = 'Kentemata'
    else: q = 'Ison'; log.append(('nobase', [c['r'] for c in g['comps']]))
    e = {'elementType': 'Note', 'quantitativeNeume': q}
    gdots = [m for m in mods if m['r'] == 'GD']
    def dside(gm):                # dotted gorgon: side from the dot's x vs the gorgon's x
        return None if not gdots else ('R' if gdots[0]['cx'] > gm['cx'] else 'L')
    # two gorgons on one compound: the one over Neanes' primary component -> gorgonNeume, the other -> secondaryGorgonNeume
    fl = sorted((m for m in mods if m['r'] == 'FLAT'), key=lambda m: m['cx'])
    flat2 = fl[0] if len(fl) > 1 and q in ('OligonPlusRunningElaphronPlusKentemata', 'RunningElaphron') else None
    gors = [m for m in mods if m['r'] in ('G', 'DG', 'TG')]
    second = None
    if len(gors) > 1:
        prim = PRIMARY.get(q)
        pc = [c for c in g['comps']+mods if c['r'] == prim] if prim else []
        ref = pc[0]['cx'] if pc else max(c['cx'] for c in g['comps'])
        gors.sort(key=lambda m: abs(m['cx']-ref)); second = gors[1]
    # rule: a digorgon that sits over the oligon part, before the kentemata, belongs to the oligon = Neanes' secondary component
    if second is None and PRIMARY.get(q) == 'K2':
        k2c = [c for c in g['comps']+mods if c['r'] == 'K2']
        for m in gors:
            if m['r'] in ('DG', 'TG') and k2c and m['cx'] < k2c[0]['x0']:
                second = m
    for m in mods:
        r = m['r']
        if m is second:
            sd = dside(m)
            # in the .byzx file secondary gorgons carry the 'Secondary' suffix (as Neanes saves them)
            if r == 'G': v = {'L': 'GorgonDottedLeft', 'R': 'GorgonDottedRight'}[sd] if sd else 'Gorgon'
            elif r == 'DG': v = {'L': 'DigorgonDottedLeft1', 'R': 'DigorgonDottedRight'}[sd] if sd else 'Digorgon'
            else: v = {'L': 'TrigorgonDottedLeft1', 'R': 'TrigorgonDottedRight'}[sd] if sd else 'Trigorgon'
            e['secondaryGorgonNeume'] = v+'Secondary'
            if r == 'DG':  # offset so the digorgon sits over the oligon (UI shows -0.98 / 0.24)
                e['secondaryGorgonNeumeOffsetX'] = -0.87; e['secondaryGorgonNeumeOffsetY'] = 0.21
            continue
        if r == 'G':
            sd = dside(m)
            e['gorgonNeume'] = {'L': 'GorgonDottedLeft', 'R': 'GorgonDottedRight'}[sd] if sd else ('Gorgon_Top' if pos(m) == 'top' else 'Gorgon_Bottom')
        elif r == 'DG':
            sd = dside(m)
            e['gorgonNeume'] = {'L': 'DigorgonDottedLeft1', 'R': 'DigorgonDottedRight'}[sd] if sd else 'Digorgon'
        elif r == 'TG':
            sd = dside(m)
            e['gorgonNeume'] = {'L': 'TrigorgonDottedLeft1', 'R': 'TrigorgonDottedRight'}[sd] if sd else 'Trigorgon'
        elif r == 'ARG': e['gorgonNeume'] = 'Argon'
        elif r == 'HEMI': e['gorgonNeume'] = 'Hemiolion'   # 2015-12-27 p139: argon sign with two steps
        elif r == 'KL': e['timeNeume'] = 'Klasma_Top' if pos(m) == 'top' else 'Klasma_Bottom'
        elif r == 'ANT': e['vocalExpressionNeume'] = 'Antikenoma'
        elif r == 'PSI': e['vocalExpressionNeume'] = 'Psifiston'
        elif r == 'ENDO': e['vocalExpressionNeume'] = 'Endofonon'; e['timeNeume'] = 'Dipli'   # 2021-01-03 p157-158: endofonon with two dots under the elaphron
        elif r == 'HET': e['vocalExpressionNeume'] = 'HeteronConnecting'
        elif r == 'HOM':      # rule 2026-12-25: a line exactly under one character = Homalon; one that starts under it and runs on under the next = HomalonConnecting
            under = any(abs(m['x0']-b['x0']) < 3 and m['x1']-b['x1'] < 6 for b in g['comps'] if b['r'] in ('O', 'I', 'P', 'E'))
            e.setdefault('vocalExpressionNeume', 'Homalon' if under else 'HomalonConnecting')
        elif r == 'YFEN': e['tie'] = 'YfenAbove'
        elif r == 'YFENB': e['tie'] = 'YfenBelow'
        elif r == 'KOR': e['koronis'] = True
        elif r == 'V': e['vareia'] = True
        elif r == 'SHARP4': e['accidental'] = 'Sharp_4_Left'   # circle below, stem up-right, one stroke across (as in the hand-made 0401)
        elif r == 'SHARP' and q == 'KentemataPlusOligon' and any(n is not m and n['r'] == 'SHARP' and n['cy'] < m['cy']-4 for n in mods): e['secondaryAccidental'] = 'Sharp_2_LeftSecondary'   # 2021-01-17 p161: two sharps, the lower one is the kentemata's
        elif r == 'SHARP': e['accidental'] = 'Sharp_2_Left'
        elif r == 'FLAT' and m is flat2: e[('secondary' if q == 'RunningElaphron' else 'tertiary')+'Accidental'] = 'Flat_2_Right'+('Secondary' if q == 'RunningElaphron' else 'Tertiary')   # 2016-12-25 p29: two flats on one compound, the left one is the apostrophos'
        elif r == 'FLAT': e['accidental'] = 'Flat_2_Right'
        elif r in ('FLAT4', 'FLAT6'):
            e['accidental'] = {'FLAT4': 'Flat_4_Right', 'FLAT6': 'Flat_6_Right'}[r]   # rule 2026-12-15: stem alone = single flat, one stroke across = double, two = triple
            if pos(m) == 'bottom': e['accidentalOffsetX'], e['accidentalOffsetY'] = -0.25, 0.85   # written under the neume: Neanes draws it on top, over the gorgon
        elif r == 'F' and q == 'OligonKentimaMiddleKentimata' and fthora2(g, q, m): e['fthora'] = m['g']['fthora']+'_Bottom'; log.append(('fthora2', q, m['g']['fthora'], m['page'], round(m['x0']), round(m['y0'])))   # Neanes gives this compound's first note only the lower fthora
        elif r == 'F' and fthora2(g, q, m): e['secondaryFthora'] = m['g']['fthora']+'_TopSecondary'; log.append(('fthora2', q, m['g']['fthora'], m['page'], round(m['x0']), round(m['y0'])))
        elif r == 'F': e['fthora'] = m['g']['fthora']+('_Top' if pos(m) == 'top' else '_Bottom')
    nd = sum(1 for m in mods if m['r'] == 'DOT')
    if nd and q != 'VareiaDotted':  # hapli stays even under an antikenoma
        e['timeNeume'] = {1: 'Hapli', 2: 'Dipli', 3: 'Tripli'}.get(nd, 'Tripli')
    return e

SECOND = {'RunningElaphron': ('E', 'A'), 'PetastiPlusRunningElaphron': ('E', 'A'), 'OligonPlusApostrophosPlusKentemata': ('K2', 'A'), 'OligonPlusHyporoePlusKentemata': ('K2', 'H'),
          'OligonPlusElaphronPlusKentemata': ('K2', 'E'), 'OligonPlusHamiliPlusKentemata': ('K2', 'HAM'),
          'OligonPlusIsonPlusKentemata': ('K2', 'It'), 'OligonPlusKentemata': ('K2', None), 'OligonKentimaMiddleKentimata': ('K2', None)}   # 2021-01-17 pp.160, 172

def fthora2(g, q, m):
    """2021-01-10 pp.108, 131-133: a fthora written at the first part of a compound (apostrophos of a running elaphron,
    hyporoe before the kentemata) belongs to that part = Neanes' secondary component, else the scale shifts by one step."""
    if q not in SECOND: return False
    al = g['comps']+[x for x in g.get('mods', []) if x['r'] in ('K2', 'Asub', 'It')]
    if SECOND[q][1] is None:      # oligon with kentemata over it: a fthora wholly left of the kentemata is the oligon's
        k2 = [x for x in al if x['r'] == 'K2']
        return bool(k2) and m['x1'] < k2[0]['x0']+1
    d = [min([abs(x['cx']-m['cx']) for x in al if x['r'] == r] or [1e9]) for r in SECOND[q]]
    return d[1] < d[0]-1 and d[1] < 1e9

def assign_lyrics(ln, res, key='chunks'):
    notes = [g for g in res if g['kind'] == 'N' and g['el']['quantitativeNeume'] not in ('Cross', 'VareiaDotted', 'Breath')]
    ch = ln[key]; amap = defaultdict(list)
    for g in notes:
        c = (g['x0']+g['x1'])/2; best = None; bd = 1e9
        for i, (x0, x1, t) in enumerate(ch):
            d = 0 if x0-2 <= c <= x1+2 else min(abs(c-x0), abs(c-x1))
            if d < bd: best, bd = i, d
        if best is not None and bd <= 6: amap[best].append(g)
    done = set()
    for i, (x0, x1, t) in enumerate(ch):
        gs = amap.get(i, [])
        if not gs:
            cand = [g for g in notes if id(g) not in done and not g.get('syl')]
            if not cand: log.append(('lostchunk', t, ln['page'])); continue
            gs = [min(cand, key=lambda g: abs((g['x0']+g['x1'])/2-(x0+x1)/2))]
            log.append(('nearest', t, ln['page'], round(x0)))
        if len(gs) == 1: gs[0]['syl'] = t
        else:
            for g, pz in zip(gs, syllabify(t, len(gs))): g['syl'] = pz or None
            log.append(('split', t, ln['page']))
        for g in gs: done.add(id(g))

def run(si):
    lines = build(si); els = []
    for li, ln in enumerate(lines):
        if RUBRICS is not None and li and lines[li-1]['page'] != ln['page']:      # 2016-12-25 p70: red rubric above the first line of a page
            for r in RUBRICS:
                if not r.get('inline', True) and r['page'] == ln['page'] and r['y'] < ln['y']-40: els.append(rubric_box(r['text'], False, 'left' if r['x'] < 100 else 'center'))
        res = cluster(ln)
        for g in res:
            if g['kind'] == 'N': g['el'] = neume(g)
            elif g['kind'] == 'T': g['el'] = {'elementType': 'Tempo', 'neume': g['tempo'], 'bpm': BPM[g['tempo']]}
            else:
                e = {'elementType': 'Martyria', 'auto': True, 'note': 'Pa', 'rootSign': 'Alpha', 'scale': 'Diatonic'}
                f = [m for m in g.get('mods', []) if m['r'] == 'F']
                f.sort(key=lambda m: m['cy'])      # two on one martyria: the one above is the fthora, the one below its root sign
                if f: e['fthora'] = f[0]['g']['fthora']+'_Top'
                if g.get('tempo'): e['tempo'] = g['tempo']+'Above'; e['bpm'] = BPM[g['tempo']]
                e['_mg'] = tuple(sorted(c['k'] for c in g['comps'])); g['el'] = e
                lt = [c for c in g['comps'] if c['k'] == 'g24']; rt = [c for c in g['comps'] if c['k'] in ('g29', 'g32', 'g41', 'g47', 'g69', 'g20')]
                if lt and rt and lt[0]['y0'] > rt[0]['y0']+4: e['_low'] = True
            if g.get('barLeft'): g['el']['measureBarLeft'] = 'MeasureBarTheseos' if g['barLeft'] == 'THES' else 'MeasureBarTopAbove' if g.get('barTop') else 'MeasureBarTop' if g.get('barShort') else 'MeasureBarRight'
            if g.get('stavros'): g['el']['stavros'] = True
            if g.get('barRight'): g['el']['measureBarRight'] = 'MeasureBarTheseos' if g['barRight'] == 'THES' else 'MeasureBarRight'
        assign_lyrics(ln, res)
        if 'chunks2' in ln:       # second (red) lyric row -> annotation
            for g in res: g['syl1'] = g.pop('syl', None)
            assign_lyrics(ln, res, 'chunks2')
            for g in res:
                g['syl2'] = g.pop('syl', None); g['syl'] = g.pop('syl1', None)
                if g.get('syl2') and g['kind'] == 'N': g['el']['_ann'] = g['syl2']
        for t in ln['small']:     # ison letters & measure numbers
            c = t['c']; x = (t['bbox'][0]+t['bbox'][2])/2
            ns = [g for g in res if g['kind'] == 'N']
            if not ns or not (c in ISON or c in '34'): continue
            g = min(ns, key=lambda g: 0 if g['x0']-1 <= x <= g['x1']+1 else min(abs(x-g['x0']), abs(x-g['x1'])))
            if c in ISON: g['el']['ison'] = ISON[c]
            else: g['el']['measureNumber'] = {'3': 'Three', '4': 'Four'}[c]
        if ln['drop']:
            dc = copy.deepcopy(DROPCAP); dc['content'] = ln['drop'][0]['c'].translate(str.maketrans('∆ABEHIKMNOPTXYZaeptdokusfglrnmhixbzyjcv', 'ΔΑΒΕΗΙΚΜΝΟΡΤΧΥΖΑΕΠΤΔΟΚΘΣΦΓΛΡΝΜΗΙΧΒΖΥΞΨΩ'))
            mid = [g for g in res if g['x1'] < ln['drop'][0]['bbox'][0]+3]   # apechema notes («Νε») written before the drop cap (2015-12-27 p109)
            if mid: dc['_mid'] = len(mid)
            else: els.append(dc)
        else: mid = []
        prev = None; lineels = []
        for g in res:
            e = g['el']
            if g['kind'] == 'N' and e['quantitativeNeume'] not in ('Cross', 'VareiaDotted', 'Breath'):
                s = g.get('syl')
                if s: e['lyrics'] = s; prev = e
                else:
                    e['lyrics'] = ''; e['isMelisma'] = True; e['isMelismaStart'] = False
                    if prev is not None: prev['isMelisma'] = True; prev['isMelismaStart'] = True
            e['_ln'] = (ln['page'], ln['y']); e['_x'] = g['x0']; lineels.append(e)
            if mid and g is mid[-1]: dc['_x'] = g['x0']+0.1; lineels.append(dc)
        if lineels:
            # rule: line breaks as in the PDF. A martyria that ends a melody (last line of the part, or the next
            # line opens a new hymn with a drop cap) goes flush right with no line break; a martyria at the end of
            # a PDF line inside a melody is not flushed right and the melody continues on the next line.
            nl = lines[li+1] if li+1 < len(lines) else None
            if lineels[-1]['elementType'] == 'Martyria' and (nl is None or nl['drop']):
                lineels[-1]['alignRight'] = True
            else:
                lineels[-1]['lineBreak'] = True
                # (Neanes ignores a line break with lineBreakType 'Justify'; an unset type = left-aligned break)
        if RUBRICS is not None:
            for r in RUBRICS:
                if r['page'] == ln['page'] and r.get('inline', True) and ln['y']-50 < r['y'] < ln['y']+5:
                    k = len([e for e in lineels if e['_x'] < r['x']])
                    tb = rubric_box(r['text'], True, 'right' if k == len(lineels) else 'left')
                    tb['_x'] = r['x']; tb['color'] = r.get('color', tb['color'])
                    if k == len(lineels) and lineels and lineels[-1].get('lineBreak'):
                        lineels[-1].pop('lineBreak'); lineels[-1].pop('lineBreakType', None); tb['lineBreak'] = True
                    lineels.insert(k, tb)
            nxt = [l for l in lines if (l['page'], l['y']) > (ln['page'], ln['y'])]
            nl = min(nxt, key=lambda l: (l['page'], l['y'])) if nxt else None
            for r in RUBRICS:
                if not r.get('inline', True) and r['page'] == ln['page'] and insec(r['page'], r['y']+15, SECT[si]) and r['y'] > ln['y'] and (nl is None or nl['page'] != r['page'] or r['y'] < nl['y']-40):
                    lineels.append(rubric_box(r['text'], False, 'left' if r['x'] < 100 else 'center'))
        els += lineels
        if RUBRICS is None and [t for t in rubr if t['page'] == ln['page'] and -50 < t['bbox'][1]-ln['y'] < 0 and t['bbox'][0] > 200]:
            els.append({'elementType': 'TextBox', 'alignment': 'right', 'color': '#FF0000', 'content': 'τὸ τρίτο', 'contentBottom': '',
                        'contentLeft': '', 'contentCenter': '', 'contentRight': '', 'fontSize': 18.666666666666668, 'fontFamily': 'GFS Didot',
                        'strokeWidth': 0, 'fontSubfamily': 'Regular', 'height': 26, 'marginTop': 0, 'marginBottom': 0, 'inline': True})
    return els

def rubric_box(text, inline, align):
    return {'elementType': 'TextBox', 'alignment': align, 'color': '#FF0000', 'content': text, 'contentBottom': '',
            'contentLeft': '', 'contentCenter': '', 'contentRight': '', 'fontSize': 18.666666666666668, 'fontFamily': 'GFS Didot',
            'strokeWidth': 0, 'fontSubfamily': 'Regular', 'height': 26, 'marginTop': 0, 'marginBottom': 0, 'inline': inline}

TRACE = []
MANUAL = set()   # (page, line y) of martyriae the plan marks as hand-set

HEADS = []
FORCE = {}       # plan key 'octaveMartyria': [[page, line y, note, scale]] = first martyria of that line, set by hand

def apos(n):
    b = n.replace('High', '').replace('Low', '')
    return NAMES.index(b)+(14 if 'High' in n else 0 if 'Low' in n else 7)-(7 if b == 'Zo' else 0)

def GMF(mg):      # 2015-02-01: a pair of signs not listed in GM, with one letter only: the letter is the note
    n = {{'g19': 'Pa', 'g24': 'Thi', 'g36': 'Vou', 'g61': 'Ni', 'g64': 'Ga', 'g68': 'Ke', 'g55': 'Zo'}[g] for g in mg or () if g in ('g19', 'g24', 'g36', 'g61', 'g64', 'g68', 'g55')}
    return n.pop() if len(n) == 1 else None

def check(allres):
    """Simulate pitch from neume steps; compare with the book's martyria. Resyncs after a mismatch."""
    p = None; bad = 0
    for si, S in enumerate(SECT):
        if S.get('startNote'): p = NAMES.index(S['startNote'].replace('High', '').replace('Low', ''))+(14 if 'High' in S['startNote'] else 0 if 'Low' in S['startNote'] else 7)
        for i, e in enumerate(allres[si]):
            if '_start' in e: p = NAMES.index(e['_start'])+7; continue   # plan key 'startMarks'
            if e['elementType'] == 'Note':
                p += sum(STEPS[e['quantitativeNeume']])
                if e['quantitativeNeume'] == 'OligonPlusHyporoePlusKentemata' and e.get('secondaryFthora', '').startswith('HardChromaticThi') and NAMES[p % 7] == 'Ke':
                    e['secondaryChromaticFthoraNote'] = 'Ke'   # 2021-01-10 p131: written on the lower step (Thi); Neanes puts it on the first (Ke)
                TRACE.append((si, i, e['quantitativeNeume'], e.get('lyrics', ''), NAMES[p % 7], e.get('_ln'), e.get('fthora', ''), e.get('gorgonNeume', '')))
            if e['elementType'] == 'Martyria':
                TRACE.append((si, i, 'MARTYRIA', GM.get(e['_mg']), NAMES[p % 7], e.get('_ln')))
                got = NAMES[p % 7]; ex = GM.get(e['_mg']) or GMF(e['_mg'])
                if ex is None: print(f'  S{si} el{i}: unknown martyria glyph group {e["_mg"]} p{e["_ln"][0]} computed {got}'); continue
                if tuple(e['_ln']) in FORCE and FORCE[tuple(e['_ln'])][0].replace('High', '').replace('Low', '') == ex and ('High' in FORCE[tuple(e['_ln'])][0]) == ('g66' in e['_mg']):   # 2021-01-10 p145: 'Ἑτέρα θέσις' starts an octave below where the music ended
                    n, sc = FORCE.pop(tuple(e['_ln'])); e.update(auto=False, note=n, scale=sc, _hand=True)
                    p = apos(n)
                    print(f'  S{si} el{i} page {e["_ln"][0]} y{e["_ln"][1]}: manual martyria {n} (octave)'); continue
                if tuple(e['_ln']) in MANUAL and got != ex:   # 2015-12-20: only the one that disagrees; others on that line stay automatic
                    # rule: a martyria at a line end that also opens what follows tells where the next melos starts,
                    # not where this one ended: write it by hand (auto off) with the book's note, not an error
                    e['auto'] = False; e['note'] = ex; e['scale'] = 'SoftChromatic' if 'g32' in e['_mg'] else 'Diatonic'
                    if got != ex: print(f'  S{si} el{i} page {e["_ln"][0]} y{e["_ln"][1]}: manual martyria {ex} (music ends on {got})')
                    p += (NAMES.index(ex)-NAMES.index(got)+3) % 7-3
                    if 'g66' in e['_mg']: e['note'] = ex+'High'   # 2021-01-03 p24: the tick
                    if e.get('_low'): e['note'] = ex+'Low'   # the book writes the low martyria with the root sign above the letter (2015-12-27 p112)
                    continue
                if got != ex:
                    bad += 1; print(f'  S{si} el{i} page {e["_ln"][0]} y{e["_ln"][1]}: computed {got}, book {ex}')
                    p += (NAMES.index(ex)-NAMES.index(got)+3) % 7-3
    return bad

if __name__ == '__main__':
    load(CFG); W = CFG['work'].rstrip('/')+'/'
    allres = {si: run(si) for si in range(len(SECT))}
    for si, els in allres.items(): print('section', si, SECT[si].get('title', ''), Counter(e['elementType'] for e in els))
    print('martyria mismatches:', check(allres))
    for els in allres.values():
        for e in els:
            if '_mg' in e: e['_mg'] = list(e['_mg'])
    json.dump(allres, open(W+'els.json', 'w'), ensure_ascii=False)
    json.dump(log, open(W+'log.json', 'w'), ensure_ascii=False)
    unk = Counter(l[1] for l in log if l[0] == 'unknown')
    json.dump([[h, n, [l[2:] for l in log if l[0] == 'unknown' and l[1] == h][:5]] for h, n in unk.most_common()], open(W+'unknown.json', 'w'))
    print('log:', dict(Counter(l[0] for l in log)), '| unknown glyph shapes:', len(unk))
