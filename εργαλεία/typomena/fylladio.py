#!/usr/bin/env python3
"""Ολόκληρη φυλλάδα (PDF από το ίδιο πρόγραμμα στοιχειοθεσίας) -> ένα .byzx για κάθε μέρος της ακολουθίας.

  python fylladio.py prep ID "C:/.../fyllada.pdf"    διαβάζει το PDF και τυπώνει ό,τι πρέπει να αποφασίσεις
  python fylladio.py run  ID                         μετατρέπει, ελέγχει και εξάγει PDF μέσω Neanes
  python fylladio.py run  ID --xwris-neanes          το ίδιο, χωρίς τον έλεγχο μέσα στο Neanes

ID = έξι ψηφία, π.χ. 150118 για 18-1-2015. Τα ενδιάμεσα μπαίνουν στο wID, τα έτοιμα .byzx στο outID.
Ανάμεσα στα δύο βήματα διόρθωσε το wID/setup.py:
  B    {(σελίδα, y): αριθμός από modekeys.json}   επικεφαλίδες ήχων που δεν αναγνωρίστηκαν (None στη λίστα)
  cut  [("82 Απολυτίκιο αγίου", σελίδα, y)]       νέο αρχείο που αρχίζει μέσα σε άλλο"""
import sys, os, json, re, shutil, subprocess, collections
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
os.environ['PYTHONUTF8'] = '1'; sys.stdout.reconfigure(encoding='utf-8')
if len(sys.argv) < 3 or sys.argv[1] not in ('prep', 'run'): sys.exit(__doc__)
CMD, K = sys.argv[1:3]; W = 'w'+K; OUT = 'out'+K
if not re.fullmatch(r'\d{6}', K): sys.exit('ID = έξι ψηφία, π.χ. 150118')
rd = lambda f: open(f, encoding='utf8', errors='replace').read()

def py(script, *a, log=None, ok=(0,)):
    r = subprocess.run([sys.executable, script, *a], capture_output=True, text=True, encoding='utf8', errors='replace')
    t = r.stdout+(r.stderr if r.returncode not in ok else '')
    if log: open(f'{W}/{log}', 'w', encoding='utf8').write(t)
    if r.returncode not in ok: print(f'!! {script}: κωδικός {r.returncode}\n'+r.stderr[-1500:])
    return t, r.returncode

def prep(pdf):
    import pymupdf
    if os.path.exists(W): sys.exit(f'Υπάρχει ήδη ο φάκελος {W}. Σβήσε τον ή δώσε άλλο ID.')
    if not os.path.isfile(pdf): sys.exit(f'Δεν βρέθηκε το PDF: {pdf} (δώσε την πλήρη διαδρομή του)')
    n = pymupdf.open(pdf).page_count; os.makedirs(W)
    open(W+'/pdfpath.txt', 'w', encoding='utf8').write(os.path.abspath(pdf).replace('\\', '/'))
    shutil.copy('glyphs.json', W); shutil.copy('filePageSetup_default.json', W+'/filePageSetup.json')
    open(W+'/lyrfix.json', 'w').write('{}')
    print(py('extract.py', pdf, '1', str(n), W)[0])
    py('hidden.py', K, '--fix', log='hidden.out'); modes = py('modes2.py', K, log='modes.log')[0]
    py('txt.py', K, log='txt.out'); gids = py('gids.py', pdf, log='gids.out')[0]; lyr = py('lyr.py', K, log='lyr.out')[0]
    G = json.load(open(W+'/glyphs.json', encoding='utf8')); U = collections.defaultdict(list)
    for o in json.load(open(W+'/imgs.json')):
        if o['id'] not in G: U[o['id']].append((o['page'], round(o['x0']), round(o['y0'])))
    print('== Επικεφαλίδες ήχων χωρίς πρότυπο (συμπλήρωσέ τες στο B):')
    print('\n'.join(l for l in modes.splitlines() if '-> None' in l) or '  καμία')
    print('== Σημάδια που δεν υπάρχουν στο glyphs.json (σελίδα, x, y):')
    for h, v in U.items(): print(' ', h, len(v), v[:4])
    if not U: print('  κανένα')
    print('== Άγνωστα γράμματα στο κείμενο (textdecode.py):\n'+(gids or '  κανένα'))
    print('== Περίεργοι κωδικοί στις συλλαβές (lyrfix.json):\n'+'\n'.join(l[:200] for l in lyr.splitlines()))
    print('== Προτεινόμενα αρχεία | σελίδα | y | σελίδα | y:\n'+py('outs.py', K)[0])
    open(W+'/setup.py', 'w', encoding='utf8').write(f"import sys; sys.path.insert(0,'.')\nimport auto\nauto.go('{K}',B={{}},cut=[])\n")
    print(f'Διόρθωσε το {W}/setup.py αν χρειάζεται, και μετά: python fylladio.py run {K}')

def cycle():
    for f in (OUT,): os.makedirs(f, exist_ok=True)
    print(py(W+'/setup.py', log='setup.log')[0])
    for _ in range(3):
        t = py('conv.py', K, log='conv.out')[0]
        if py('automart.py', K, ok=(0, 3))[1]: break
        py(W+'/setup.py')
    return t

def heteron(t):      # «Ἕτερον» of the hard chromatic doxology: starts again from Pa though Thi is printed
    m = re.search(r'S[01] el722 page (\d+) y(\d+): computed Ni, book Thi  \[mid\]', t)
    if not m: return False
    o = re.search(r"octave added \[\[(\d+), (\d+), 'Ni', 'Diatonic'\]\]", t)
    py('oct.py', K, f'{m[1]},{m[2]},Thi,HardChromatic', *([f'-{o[1]},{o[2]}'] if o and 0 <= int(o[1])-int(m[1]) <= 1 else [])); return True

def run(neanes=True):
    if not os.path.exists(W+'/setup.py'): sys.exit('Τρέξε πρώτα prep')
    t = cycle()
    if heteron(t): t = cycle()
    print('== Μετατροπή (computed = από τους χαρακτήρες, book = μαρτυρία του βιβλίου):')
    print('\n'.join(l for l in t.splitlines() if 'nearest' not in l))
    if neanes:
        print('== Σύγκριση μέσα στο Neanes:\n'+py('nean.py', K, log='nean.out')[0])
        py('wraps.py', K, log='wraps.out')
        for _ in range(2):      # lines too long for the page: closer spacing for that file only
            if py('tight.py', K, log='tight.out', ok=(0, 3))[1]: break
            N = re.findall(r"'(\d\d)'", rd(W+'/tight.out')); py(W+'/setup.py'); py('conv.py', K, *N); print(py('nean.py', K, *N)[0]); py('wraps.py', K, log='wraps.out')
        print('== Γραμμές που δεν χωρούν:\n'+rd(W+'/wraps.out'))
    print('== Σημάδια ανά σελίδα (βιβλίο, αποτέλεσμα):\n'+py('count.py', K, log='c1.log')[0])
    print('== Κείμενο που λείπει:\n'+py('textcheck.py', W+'/plan.json', log='c2.log')[0])
    print('== Περίεργοι χαρακτήρες:\n'+py('odd.py', K, log='c3.log')[0]); print(py('stray.py', K)[0])

prep(sys.argv[3]) if CMD == 'prep' else run('--xwris-neanes' not in sys.argv)
