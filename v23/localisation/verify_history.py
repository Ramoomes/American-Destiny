"""Read-only regression: frozen source pairs, real candidate pair if supplied, GEKS and semantics.

Run from the repository root: python v23/localisation/verify_history.py [--candidates PATH_TO_DIST_V23]
No writes, network, game or fixtures with invented content required. The two prior source archives
provide Safe/Experimental edition-specific keysets, not a claim of identical new packaging.
"""
import argparse
import codecs
import csv
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

import history as h

def loc(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.endswith('/'+h.FILE)]
        assert len(names)==1, (path,names)
        return z.read(names[0])

def parse(raw, lang, decode=True):
    assert raw.startswith(codecs.BOM_UTF8)
    s=raw.decode('utf-8-sig')
    if lang=='RU_GEKS' and decode:
        c=h._codec();m=c.mapping()
        x=c.convert(s,m,'decode')
        assert c.convert(x,m,'encode')==s
        s=x
    lines=s.split('\n')
    assert lines[0]=='l_english:' and lines[-1]==''
    vals={}
    for line in lines[1:-1]:
        m=h.ROW.fullmatch(line);assert m,line
        k=m[1].strip();assert k not in vals and m[2] and '"' not in m[2]
        vals[k]=m[2]
    return vals

def check(repo, candidates=None):
    rows=h.load_rows()
    notes=json.loads((h.HERE.parent/'gameplay/notes.json').read_text())
    anchors={x for r in rows for x in r['source'].split(';')}
    cited={r['id'] for r in csv.DictReader((h.HERE/'sources.csv').open())}
    assert anchors==cited
    baseline=repo/'dist'
    stats=[]
    for ed in ['Safe','Experimental']:
        sets=[]
        for lang in ['EN','RU_GEKS']:
            original=loc(baseline/f'American_Destiny_2.2_{lang}_{ed}.zip')
            basic={h.FILE:original}
            base_vals=parse(original,lang)
            h.apply(basic,ed,lang,notes={})
            expected={h.FILE:original}
            h.apply(expected,ed,lang)
            raw=expected[h.FILE]
            v=parse(raw,lang)
            if candidates:
                keys=list(Path(candidates).rglob(f'*2.3*{lang}*{ed}*.zip'))
                assert len(keys)==1, keys
                actual=parse(loc(keys[0]),lang)
                # Other approved subsystems may install additional text; verify every narrative/feedback key.
                for k in {r['key'] for r in rows if r['key'] in v}|notes.keys(): assert actual[k]==v[k],k
            encoded_old,encoded_new=parse(original,lang,False),parse(raw,lang,False)
            changed={k for k in encoded_old if encoded_old[k]!=encoded_new[k]}
            assert changed=={r['key'] for r in rows if r['key'] in base_vals}
            assert set(v)-set(base_vals)==set(notes)
            assert set(parse(basic[h.FILE],lang))==set(base_vals)
            lk=h._language(lang)
            assert all(v[r['key']]==r[lk] for r in rows if r['key'] in v)
            assert all(v[k]==pair[lk.upper()] for k,pair in notes.items())
            # The company's game-facing title, modifier, branch, and charter all use
            # one period designation. Names/dates of historical prototypes survive
            # in the description only, not as corporations founded before their era.
            labels = {
                'ford': ('Assembly workshops','Сборочные мастерские','Ford Motor Company (1903)'),
                'standard': ('Marine stores','Судовое снабжение','Standard Oil (1870)'),
                'steel': ('Iron and steel works','Металлургические заводы','U.S. Steel (1901)'),
            }
            for f,(en,ru,inspiration) in labels.items():
                label=en if lk=='en' else ru
                assert v[f'ad_v2_invest_{f}_title']==label
                assert v[f'ad_v2_{f}_capital']==label
                assert v[f'ad_exp_company_{f}']==v[f'ad_exp_company_{f}_charter_title']==label
                assert v[f'ad_21_works_{f}'].startswith(label)
                assert inspiration in v[f'ad_exp_company_{f}_charter_desc']
            for name in ('Ford Motor Company','Ford workshops','Standard Oil','U.S. Steel'):
                assert not any(name in val for k,val in v.items() if not k.endswith('_charter_desc'))
            # This option creates the centre for an existing Irish community; it does
            # not recognise a centre that was already registered.
            assert v['ad_v04_migration_existing']==('Establish an Irish community centre' if lk=='en' else 'Учредить ирландский общинный центр')
            assert all(not re.search(r'[а-яА-ЯЁё]',x) for x in v.values()) if lang=='EN' else all(re.search(r'[а-яА-ЯЁё]',v[k]) for k in changed)
            assert not any('TODO' in v[k] for k in changed)
            tokens=h._codec().TOKEN
            assert all(tokens.findall(base_vals[k])==tokens.findall(v[k]) for k in changed)
            sets.append(set(v))
            stats.append(dict(edition=ed,lang=lang,narrative=len(changed),new_tooltips=len(notes),untouched=len(base_vals)-len(changed),keys=len(v),localisation_sha256=hashlib.sha256(raw).hexdigest()))
        assert sets[0]==sets[1], ed
    print(json.dumps({'scope':'four frozen payload overlays; byte/format and decoded text only, not engine or visual','g1b_anchors':len(anchors),'candidate_checked':bool(candidates),'results':stats},indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--candidates',type=Path);args=ap.parse_args()
    check(h.REPO,args.candidates)
