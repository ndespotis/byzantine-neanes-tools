#!/usr/bin/env python3
"""Assemble .byzx files from WORK/els.json.
usage: build.py CONFIG.json TEMPLATE.byzx OUTDIR
TEMPLATE = any existing Neanes file (only version/pageSetup/paragraphStyles/headers/footers are reused),
e.g. a blank document made with the Neanes create_document + save_document tools.
CONFIG 'outputs': [{"file":"Name.byzx","sections":[0,1,...]}]; default = one file per section named by its title."""
import json, sys, copy
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'
cfg = json.load(open(sys.argv[1])); tpl = json.load(open(sys.argv[2])); OUT = sys.argv[3].rstrip('/')+'/'
W = cfg['work'].rstrip('/')+'/'; allres = json.load(open(W+'els.json')); MK = json.load(open(HERE+'/modekeys.json'))
TITLE = {'elementType': 'TextBox', 'alignment': 'center', 'color': '#FF0000', 'content': '', 'contentBottom': '', 'contentLeft': '', 'contentCenter': '',
         'contentRight': '', 'fontSize': 26.666666666666668, 'fontFamily': 'GFS Didot', 'strokeWidth': 0, 'fontSubfamily': 'Regular', 'height': 40,
         'marginTop': 0, 'marginBottom': 0}
outs = cfg.get('outputs') or [{'file': s['title']+'.byzx', 'sections': [i]} for i, s in enumerate(cfg['sections'])]
for o in outs:
    d = {k: copy.deepcopy(tpl[k]) for k in ('version', 'appVersion', 'pageSetup', 'paragraphStyles', 'headers', 'footers') if k in tpl}
    els = []; has_ann = False
    for si in o['sections']:
        S = cfg['sections'][si]
        if S.get('title'):
            t = copy.deepcopy(TITLE); t['content'] = S['title']
            if S.get('titleSmall'): t.update(fontSize=18.666666666666668, height=26)
            els.append(t)
        if S.get('composer'):
            c = copy.deepcopy(TITLE); c.update(content=S['composer'], alignment='right', fontSize=18.666666666666668, height=26); els.append(c)
        if S.get('modeKey'):
            k = str(S['modeKey'])
            if k not in MK: sys.exit(f'modeKey {k} not in modekeys.json - get it with the Neanes get_mode_key_templates tool and add it')
            els.append(copy.deepcopy(MK[k]))
        body = copy.deepcopy(allres[str(si)])
        for e in body:
            e.pop('lineBreak', None); e.pop('lineBreakType', None); e.pop('_ln', None); e.pop('_mg', None); e.pop('_x', None)
            if '_ann' in e:
                has_ann = True
                e['annotations'] = [{'elementType': 'Annotation', 'x': 0, 'y': 79,
                                     'text': '<p class="neanes-paragraph-style-annotation">%s</p>' % e.pop('_ann')}]  # y 79 + lyricsVerticalOffset -11: red row tight under black
        for j, e in enumerate(body):
            if e['elementType'] == 'DropCap' and j > 0:
                body[j-1]['lineBreak'] = True; body[j-1]['lineBreakType'] = 'Left'
        if els and els[-1]['elementType'] not in ('TextBox', 'ModeKey'):
            els[-1]['lineBreak'] = True; els[-1]['lineBreakType'] = 'Left'
        els += body
    els.append({'elementType': 'Empty'})
    for i, e in enumerate(els): e['id'] = i+1
    if has_ann: d['pageSetup'].update(lineHeight=104, lyricsVerticalOffset=-11)
    d['pageSetup']['alignIsonIndicators'] = True    # rule: nothing may overlap, but keep lines tight
    d['staff'] = {'elements': els, 'lyrics': {'text': ''}}
    json.dump(d, open(OUT+o['file'], 'w'), ensure_ascii=False, indent=1)
    print(o['file'], len(els), 'elements')
