#!/usr/bin/env python3
"""Άνοιγμα .byzx στο Neanes χωρίς παράθυρο και εξαγωγή PDF:  python byzx2pdf.py FAKELOS_PDF arxeio1.byzx [arxeio2.byzx ...]
Τυπώνει και τις μαρτυρίες που υπολόγισε το Neanes, για σύγκριση με το βιβλίο."""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
if len(sys.argv) < 3: sys.exit(__doc__)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'typomena'))
from neanes_api import Neanes
GR = {'Ni': 'Νη', 'Pa': 'Πα', 'Vou': 'Βου', 'Ga': 'Γα', 'Thi': 'Δι', 'Ke': 'Κε', 'Zo': 'Ζω'}
out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); N = Neanes()
try:
    for f in sys.argv[2:]:
        d = N.open(f); M = []; off = 0
        while True:
            r = N.tool('get_elements', documentId=d['documentId'], offset=off, limit=500, properties=['note'])['result']
            M += [e['properties']['note'] for e in r['elements'] if e['elementType'] == 'Martyria']; off = r.get('nextOffset')
            if not off: break
        p = os.path.join(out, os.path.basename(f)[:-5]+'.pdf')
        x = N.tool('export_pdf', documentId=d['documentId'], expectedRevision=d['revision'], filePath=p, overwrite=True)
        print(os.path.basename(f), 'OK' if x.get('success') else x)
        print('  μαρτυρίες στο Neanes:', ' '.join(GR[m.replace('High', '').replace('Low', '')]+('΄' if 'High' in m else ',' if 'Low' in m else '') for m in M))
finally: N.close()
