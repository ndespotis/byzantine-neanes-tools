#!/usr/bin/env python3
"""Πρόχειρη ανάγνωση σαρωμένων σελίδων της Μουσικής Κυψέλης (ή άλλου βιβλίου με τα ΙΔΙΑ τυπογραφικά στοιχεία).

  python anagnorise.py BIBLIO.pdf 139-142 FAKELOS

Γράφει FAKELOS/d/ΣΕΛΙΔΑ.txt (προσχέδιο για διόρθωση) και FAKELOS/ov/ΣΕΛΙΔΑ.png (η σελίδα με το διάβασμα κάτω από κάθε σειρά).
Το προσχέδιο ΘΕΛΕΙ διόρθωση με το μάτι: στη Μουσική Κυψέλη άλλαξε περίπου 1 στα 16 σημάδια και 1 στις 8 συλλαβές.
Σε άλλη τυπογραφία τα κέντρα (kentra_n.npy, kentra_l.npy) και οι πίνακες στα asm.py / lyr.py δεν ισχύουν: φτιάχνονται από την αρχή με το cl2.py."""
import sys, os, pickle, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 4: sys.exit(__doc__)
pdf = os.path.abspath(sys.argv[1]); a, z = map(int, sys.argv[2].split('-')); D = os.path.abspath(sys.argv[3])
os.makedirs(D+'/ocr', exist_ok=True); os.makedirs(D+'/pg', exist_ok=True); os.chdir(D); sys.path.insert(0, HERE)
env = {**os.environ, 'PYTHONUTF8': '1', 'OC': 'ocr', 'PYTHONPATH': HERE}
if __name__ == '__main__':
    import pymupdf
    doc = pymupdf.open(pdf)
    for p in range(a, z+1):
        if not os.path.exists(f'pg/{p}.png'): doc[p-1].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY).save(f'pg/{p}.png')
    from seg import seg
    from seg2 import rows
    R = [seg(p) for p in range(a, z+1)]; pickle.dump({p: (ang, rows(C)) for p, ang, _, C in R}, open('ocr/rows.pkl', 'wb'))
    for s in (['comp.py'], ['lab2.py'], ['draft.py', f'{a}-{z}']): subprocess.run([sys.executable, HERE+'/'+s[0], *s[1:]], check=True, env=env)
    print('έτοιμα:', D)
