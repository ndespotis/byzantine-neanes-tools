#!/usr/bin/env python3
"""Ένα ή λίγα κομμάτια από PDF του ίδιου προγράμματος στοιχειοθεσίας -> .byzx

  python kommati.py cfg.json FAKELOS_EXODOU

Αντίγραψε το cfg_paradeigma.json και άλλαξε pdf, sections, outputs. Διαβάζει μόνο τις σελίδες των sections."""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3: sys.exit(__doc__)
cfg = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2]); os.chdir(HERE); os.makedirs(out, exist_ok=True)
C = json.load(open(cfg, encoding='utf8')); os.makedirs(C['work'], exist_ok=True)
env = {**os.environ, 'PYTHONUTF8': '1'}; S = C['sections']
def py(*a): subprocess.run([sys.executable, *map(str, a)], check=True, env=env)
py('extract.py', C['pdf'], min(s['start'][0] for s in S), max(s['end'][0] for s in S), C['work'])
py('convert.py', cfg); py('build.py', cfg, 'protypo.byzx', out)
