#!/usr/bin/env python3
"""Μεταγραφή σε απλό κείμενο -> έλεγχος φωνών και συλλαβών -> αρχείο Neanes (.byzx)

  python keimeno2byzx.py metagrafi.txt ["Εξοδος.byzx"]      χωρίς δεύτερο όρισμα κάνει μόνο τον έλεγχο

Η μορφή του κειμένου περιγράφεται στο MORFI_KEIMENOU.md. Για το διάβασμα από εικόνα δες τον οδηγό."""
import sys, json, re, copy, os
sys.stdout.reconfigure(encoding='utf-8'); HERE = os.path.dirname(os.path.abspath(__file__))
# code -> (Neanes name, steps)
Q = dict(I=('Ison', 0), O=('Oligon', 1), P=('Petasti', 1), Kk=('Kentemata', 1), A=('Apostrophos', -1), E=('Elaphron', -2), H=('Hyporoe', -2), HAM=('Hamili', -4),
 EA=('ElaphronPlusApostrophos', -3), RE=('RunningElaphron', -2), IA=('IsonPlusApostrophos', -1), HE=('HamiliPlusElaphron', -6), HEA=('HamiliPlusElaphronPlusApostrophos', -7), HaA=('HamiliPlusApostrophos', -5),
 OK=('OligonPlusKentemata', 2), KO=('KentemataPlusOligon', 2), OIK=('OligonPlusIsonPlusKentemata', 1), OAK=('OligonPlusApostrophosPlusKentemata', 0), OEK=('OligonPlusElaphronPlusKentemata', -1),
 OHK=('OligonPlusHyporoePlusKentemata', -1), ORK=('OligonPlusRunningElaphronPlusKentemata', -1), OEAK=('OligonPlusElaphronPlusApostrophosPlusKentemata', -2), OHaK=('OligonPlusHamiliPlusKentemata', -3),
 OI=('OligonPlusIson', 0), OA=('OligonPlusApostrophos', -1), OE=('OligonPlusElaphron', -2),
 Ob=('OligonPlusKentimaBelow', 2), Ok=('OligonPlusKentima', 2), Oa=('OligonPlusKentimaAbove', 3), OMK=('OligonKentimaMiddleKentimata', 3), OHr=('OligonPlusHypsiliRight', 4), OHl=('OligonPlusHypsiliLeft', 5),
 OHh=('OligonPlusHypsiliPlusKentimaHorizontal', 6), OHv=('OligonPlusHypsiliPlusKentimaVertical', 7), OHH=('OligonPlusDoubleHypsili', 8), OKHH=('OligonKentimataDoubleYpsili', 9),
 OHKr=('OligonPlusKentemataPlusHypsiliRight', 5), OHKl=('OligonPlusKentemataPlusHypsiliLeft', 6),
 PI=('PetastiWithIson', 0), PO=('PetastiPlusOligon', 2), PK=('PetastiPlusKentimaAbove', 3), PHr=('PetastiPlusHypsiliRight', 4), PHl=('PetastiPlusHypsiliLeft', 5),
 PHh=('PetastiPlusHypsiliPlusKentimaHorizontal', 6), PHv=('PetastiPlusHypsiliPlusKentimaVertical', 7), PHH=('PetastiPlusDoubleHypsili', 8),
 PA=('PetastiPlusApostrophos', -1), PE=('PetastiPlusElaphron', -2), PH=('PetastiPlusHyporoe', -2), PRE=('PetastiPlusRunningElaphron', -2), PEA=('PetastiPlusElaphronPlusApostrophos', -3))
SIL = {'VD': 'VareiaDotted', 'X': 'Cross', 'BR': 'Breath'}      # signs without a voice and without a syllable
T, G, V = 'timeNeume', 'gorgonNeume', 'vocalExpressionNeume'
MOD = {'k': (T, 'Klasma_Top'), 'kb': (T, 'Klasma_Bottom'), 'd1': (T, 'Hapli'), 'd2': (T, 'Dipli'), 'd3': (T, 'Tripli'), 'd4': (T, 'Tetrapli'),
 'g': (G, 'Gorgon_Top'), 'gb': (G, 'Gorgon_Bottom'), 'gr': (G, 'GorgonDottedRight'), 'gl': (G, 'GorgonDottedLeft'), 'dg': (G, 'Digorgon'), 'tg': (G, 'Trigorgon'), 'ar': (G, 'Argon'), 'hem': (G, 'Hemiolion'),
 'g2': ('secondaryGorgonNeume', 'GorgonSecondary'), 'an': (V, 'Antikenoma'), 'ps': (V, 'Psifiston'), 'het': (V, 'HeteronConnecting'), 'hm': (V, 'Homalon'), 'hmc': (V, 'HomalonConnecting'),
 'sh': ('accidental', 'Sharp_2_Left'), 'fl': ('accidental', 'Flat_2_Right'), 'yf': ('tie', 'YfenAbove'), 'bar': ('measureBarLeft', 'MeasureBarRight')}
F = {'fΠ': 'DiatonicPa', 'fΒ': 'DiatonicVou', 'fΓ': 'DiatonicGa', 'fΔ': 'DiatonicThi', 'fΚ': 'DiatonicKe', 'fΖ': 'DiatonicZo', 'fΝ': 'DiatonicNiHigh', 'fΝl': 'DiatonicNiLow', 'fSΔ': 'SoftChromaticThi',
 'fSΠ': 'SoftChromaticPa', 'fHΠ': 'HardChromaticPa', 'fHΔ': 'HardChromaticThi', 'fE': 'Enharmonic', 'fZ': 'Zygos', 'fGF': 'GeneralFlat', 'fGS': 'GeneralSharp'}
L = 'ΝΠΒΓΔΚΖ'; ORD = ['Ni', 'Pa', 'Vou', 'Ga', 'Thi', 'Ke', 'Zo']; GR = ['Νη', 'Πα', 'Βου', 'Γα', 'Δι', 'Κε', 'Ζω']
ROOT = dict(Ν='Delta', Π='Alpha', Β='Legetos', Γ='Nana', Δ='DeltaDotted', Κ='AlphaDotted', Ζ='Varys')
LAT = str.maketrans('PBGDKZN', 'ΠΒΓΔΚΖΝ')      # M=P or M=Π, fD or fΔ
def name(p): return ORD[p % 7]+('High' if p >= 6 else 'Low' if p < -1 else '')
def gname(p): return GR[p % 7]+('΄' if p >= 7 else ',' if p < 0 else '')
def note(s):
    s = s.strip(); b = s.rstrip("΄',"); b = {'NI': 'Νη', 'PA': 'Πα', 'VOU': 'Βου', 'GA': 'Γα', 'DI': 'Δι', 'KE': 'Κε', 'ZO': 'Ζω'}.get(b.upper(), b)
    if b not in GR: sys.exit(f'άγνωστος φθόγγος: {s}')
    return GR.index(b)+(7 if s[-1] in "΄'" else -7 if s[-1] == ',' else 0)
def tb(c, fs, h, al='center', **k): return dict({'elementType': 'TextBox', 'alignment': al, 'color': '#FF0000', 'content': c, 'contentBottom': '', 'contentLeft': '', 'contentCenter': '', 'contentRight': '',
    'fontSize': fs, 'fontFamily': 'GFS Didot', 'strokeWidth': 0, 'fontSubfamily': 'Regular', 'height': h, 'marginTop': 0, 'marginBottom': 0}, **k)

def convert(path):
    MK = json.load(open(HERE+'/modekeys.json', encoding='utf8')); els = []; p = None; v = False; err = []; nm = nn = n = 0; seg = []; pend = None
    def brk():
        if els and els[-1]['elementType'] in ('Note', 'Martyria', 'Tempo'):
            els[-1]['lineBreak'] = True
            if els[-1]['elementType'] == 'Martyria': els[-1]['alignRight'] = True
            else: els[-1]['lineBreakType'] = 'Left'
    def music(no, line, ly):
        nonlocal p, v, nm, nn, seg
        toks = line.split(); ly = ly.split()
        isnote = lambda t: t not in ('V', 'END') and t not in SIL and '=' not in t
        k = sum(map(isnote, toks))
        if k != len(ly): err.append(f'γραμμή {no}: {k} χαρακτήρες, {len(ly)} συλλαβές'); ly += ['-']*(k-len(ly))
        i = 0
        for t in toks:
            if t == 'V': v = True; continue
            if t == 'END': continue
            if t in SIL: els.append({'elementType': 'Note', 'quantitativeNeume': SIL[t]}); continue
            if t.startswith('T='): els.append({'elementType': 'Tempo', 'neume': t[2:], 'bpm': {'Quick': 168, 'Quicker': 208}.get(t[2:], 80)}); continue
            if t.startswith('RUB='): els.append(tb(t[4:].replace('_', ' '), 16, 24, 'left', inline=True)); continue
            h, *ms = t.split('.'); ms = [m if m in MOD or m in F else (m[0]+m[1:].translate(LAT) if m[:1] == 'f' else m) for m in ms]
            if p is None: sys.exit('λείπει το @αρχή πριν από τη γραμμή %d' % no)
            if h.startswith('M='):
                nm += 1; b = h[2:].translate(LAT); hand = b.endswith('!'); b = b[0]
                if b not in L: err.append(f'γραμμή {no}: άγνωστη μαρτυρία {t}'); continue
                e = {'elementType': 'Martyria', 'auto': True, 'rootSign': 'Alpha', 'scale': 'Diatonic'}
                if L[p % 7] != b:
                    df = (L.index(b)-p+3) % 7-3
                    if not hand: err.append(f'γραμμή {no}: στη μαρτυρία {GR[L.index(b)]} οι χαρακτήρες βγάζουν {gname(p)} (διαφορά {df:+d})\n      από την προηγούμενη μαρτυρία: '+' '.join(seg))
                    p += df
                if hand:
                    ex = [m for m in ms if m not in F]; r = ex[0] if ex else ROOT[b]; e.update(auto=False, rootSign=r, rootSignOverride=r, scale=ex[1] if len(ex) > 1 else 'Diatonic')
                e['note'] = name(p); seg = []
                for m in ms:
                    if m in F:
                        e['fthora'] = F[m]+'_Top'
                        if 'Chrom' in F[m]: e['chromaticFthoraNote'] = 'Pa' if F[m].endswith('Pa') else 'Thi'
                    elif not hand: err.append(f'γραμμή {no}: άγνωστο {m} στο {t}')
                els.append(e); continue
            if h not in Q: err.append(f'γραμμή {no}: άγνωστος χαρακτήρας {t}'); i += 1; continue
            p += Q[h][1]; nn += 1; e = {'elementType': 'Note', 'quantitativeNeume': Q[h][0]}; l = ly[i]; i += 1; seg.append(f'{t}→{gname(p)}')
            if '^' in l:
                d, l = l.split('^'); brk()
                els.append({'elementType': 'DropCap', 'content': d, 'fontFamily': 'Athonite', 'fontSize': 80, 'fontWeight': '400', 'fontStyle': 'normal', 'strokeWidth': 0, 'color': '#FF0000', 'useDefaultStyle': True, 'lineSpan': 1})
            if l not in ('-', ''): e['lyrics'] = l.replace('_', '\u00a0')
            if v: e['vareia'] = True; v = False
            if ('k' in ms or 'kb' in ms) and 'd2' in ms: ms = [m for m in ms if m not in ('k', 'kb', 'd2')]+['d3']      # klasma + dipli = three beats more
            for m in ms:
                if m in F:
                    e['fthora'] = F[m]+'_Top'
                    if 'k' in ms: e['fthoraOffsetX'] = 0.6
                    if 'Chrom' in F[m]: e['chromaticFthoraNote'] = 'Pa' if F[m].endswith('Pa') else 'Thi'
                elif m in MOD:
                    f, w = MOD[m]
                    if f in e: err.append(f'γραμμή {no}: δύο σημάδια του ίδιου είδους στο {t}')
                    else: e[f] = w
                elif len(m) == 2 and m[0] == 'n' and (m == 'ni' or m[1].upper().translate(LAT) in L):      # red letter of the note printed beside the sign
                    c = 'Δ' if m == 'ni' else m[1].upper().translate(LAT)
                    if L[p % 7] == c: e.update(noteIndicator=True, noteIndicatorOffsetX=-0.55)
                    else:
                        err.append(f'γραμμή {no}: το βιβλίο γράφει {c} αλλά οι χαρακτήρες βγάζουν {gname(p)} στο {t} (μπήκε ως σχόλιο)')
                        e['annotations'] = [{'elementType': 'Annotation', 'x': -4, 'y': -17, 'text': '<p class="neanes-paragraph-style-annotation"><span style="color:#FF0000;font-size:10pt;">%s</span></p>' % c}]
                else: err.append(f'γραμμή {no}: άγνωστο {m} στο {t}')
            els.append(e)
    first = True
    for no, l in enumerate(open(path, encoding='utf-8-sig'), 1):
        l = l.strip()
        if not l or l.startswith('//'): continue
        if l[0] == '@':
            k, _, a = l[1:].partition(' '); a = a.strip()
            if k in ('τίτλος', 'titlos'): brk(); els.append(tb(a, 24, 38))
            elif k in ('κομμάτι', 'kommati'): brk(); els.append(tb(a, 22, 34, marginTop=0 if first else 10)); first = False
            elif k in ('σημείωση', 'simeiosi'): brk(); els.append(tb('('+a+')', 16, 24))
            elif k in ('ήχος', 'ixos'):
                b = a.split()
                if b[0] not in MK: sys.exit(f'γραμμή {no}: δεν υπάρχει ήχος {b[0]} στο modekeys.json')
                brk(); m = copy.deepcopy(MK[b[0]]); m.update(color='#FF0000', fontSize=34.666666666666664, height=60, marginBottom=8, useDefaultStyle=True)
                if len(b) > 1: m.update(tempo=b[1], tempoAlignRight=True, bpm={'Quick': 168, 'Quicker': 208}.get(b[1], 80))
                els.append(m)
            elif k in ('αρχή', 'arxi'): p = note(a); seg = []
            else: err.append(f'γραμμή {no}: άγνωστη εντολή @{k}')
        elif l[0] == '>':
            if pend is None: err.append(f'γραμμή {no}: συλλαβές χωρίς χαρακτήρες'); continue
            music(*pend, l[1:]); pend = None
        else:
            if pend: err.append(f'γραμμή {pend[0]}: λείπουν οι συλλαβές (γραμμή με >)')
            pend = (no, l)
    if pend: err.append(f'γραμμή {pend[0]}: λείπουν οι συλλαβές (γραμμή με >)')
    brk(); return els, err, nn, nm

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    els, err, nn, nm = convert(sys.argv[1])
    print(f'{nn} χαρακτήρες, {nm} μαρτυρίες, {len(err)} παρατηρήσεις'); print('\n'.join('  '+e for e in err))
    if len(sys.argv) > 2:
        t = json.load(open(HERE+'/protypo.byzx', encoding='utf8')); d = {k: t[k] for k in ('version', 'appVersion', 'pageSetup', 'paragraphStyles', 'headers', 'footers') if k in t}
        d['pageSetup'].update(lineHeight=92, alignIsonIndicators=True); els.append({'elementType': 'Empty'})
        for i, e in enumerate(els, 1): e['id'] = i
        d['staff'] = {'elements': els, 'lyrics': {'text': ''}}
        if os.path.exists(sys.argv[2]) and '--again' not in sys.argv: sys.exit(f'Υπάρχει ήδη: {sys.argv[2]} (δεν το πείραξα· βάλε --again για να γραφτεί από πάνω)')
        json.dump(d, open(sys.argv[2], 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('γράφτηκε', sys.argv[2])
