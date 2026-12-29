#!/usr/bin/env python3
"""Carry a converter rule change into .byzx files somebody may already have edited by hand.
usage: patch.py OLD_els.json NEW_els.json SECTIONS CURRENT.byzx OUT.byzx
  OLD/NEW = convert.py output before/after the rule change; SECTIONS = comma list of section indexes in that file (e.g. 0,1,2)
Notes and martyriae are aligned by quantitativeNeume sequence (difflib). An attribute is changed only where the converter's
output changed AND the file still holds the converter's old value - so his own edits are never overwritten."""
import json, sys, difflib
old, new, secs, cur, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3].split(','), sys.argv[4], sys.argv[5]
SKIPK = {'_ln', '_mg', '_ann', '_x', 'lineBreak', 'lineBreakType', 'id', 'auto', 'note', 'rootSign', 'scale'}
notes = lambda E: [e for e in E if e.get('elementType') in ('Note', 'Martyria')]   # notes + martyriae (fthoras on martyriae)
O = notes(sum((old[s] for s in secs), [])); N = notes(sum((new[s] for s in secs), []))
assert len(O) == len(N), 'old/new note counts differ - rule changed the neume split; align the file to NEW directly instead'
d = json.load(open(cur)); C = notes(d['staff']['elements'])
sm = difflib.SequenceMatcher(None, [e.get('quantitativeNeume', 'M') for e in C], [e.get('quantitativeNeume', 'M') for e in O], autojunk=False)
done = kept = 0
for b in sm.get_matching_blocks():
    for k in range(b.size):
        c, o, n = C[b.a+k], O[b.b+k], N[b.b+k]
        for key in (set(o) | set(n)) - SKIPK:
            if o.get(key) == n.get(key): continue
            if c.get(key) != o.get(key): kept += 1; continue      # he changed it himself
            if key in n: c[key] = n[key]
            else: c.pop(key, None)
            done += 1
json.dump(d, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(out, 'changed', done, '| left as he set them', kept, '| aligned', sum(b.size for b in sm.get_matching_blocks()), 'of', len(C))
