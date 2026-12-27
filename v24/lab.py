"""Stage only H11 additions in a fresh directory OUTSIDE the repository.
The local effective GUI remains private. This is never called by build or install.
"""
import argparse, re, tempfile
from pathlib import Path
from package import ROOT, localise
from pilot import P, LABELS, check


def attach(raw):
    # Mask quotes/comments when tracking depth, identify only direct name fields.
    token = rb'#[^\r\n]*|"(?:[^"\\]|\\.)*"|[{}]|\bname\s*=\s*(?:"countrygovernmentview"|countrygovernmentview\b)'
    stack, matches = [], []
    if b'ad_24_congress_window' in raw:
        raise ValueError('pilot already present')
    for t in re.finditer(token,raw):
        if t[0]==b'{':stack.append(False)
        elif t[0]==b'}':
            if not stack:raise ValueError('unexpected closing brace')
            if stack.pop():matches.append(t.start())
        elif t[0].startswith(b'name'):
            if not stack or stack[-1]:raise ValueError('ambiguous root')
            stack[-1]=True
    if stack or len(matches)!=1:raise ValueError('expected one complete countrygovernmentview')
    pos=matches[0]
    return raw[:pos]+b'\n'+(P/'ad_24.gui').read_bytes()+raw[pos:]


def stage(layout,dest,lang):
    if dest.resolve().is_relative_to(ROOT) or dest.exists():
        raise ValueError('select an unused private folder outside the repository')
    files={'interface/countrygovernmentview.gui':attach(layout.read_bytes()),
           'common/custom_gui/ad_24.txt':(P/'ad_24.txt').read_bytes(),
           'interface/ad_24.gfx':(P/'ad_24.gfx').read_bytes(),
           'localisation/ad_24_lab_l_english.yml':b'\xef\xbb\xbfl_english:\n'+localise(LABELS,lang)}
    for name in ('ad_24_brass.dds','ad_24_plate.dds'):
        files['gfx/interface/'+name]=(P/name).read_bytes()
    dest.mkdir(parents=True)
    for rel,data in files.items():
        out=dest/rel
        out.parent.mkdir(exist_ok=True,parents=True)
        with out.open('xb') as stream:stream.write(data)


def smoke():
    sample=b'guiTypes = { windowType = { name = "countrygovernmentview" # }\n iconType = { name = "child" } } }'
    for bad in (sample+sample,sample[:-1],b'other = {}',attach(sample)):
        try:attach(bad)
        except ValueError:continue
        raise AssertionError('invalid host accepted')
    with tempfile.TemporaryDirectory() as tmp:
        layout=Path(tmp)/'fixture.gui'
        layout.write_bytes(sample)
        for lang in ('EN','RU'):
            out=Path(tmp)/lang
            stage(layout,out,lang)
            result=(out/'interface/countrygovernmentview.gui').read_bytes()
            assert result.replace(b'\n'+(P/'ad_24.gui').read_bytes(),b'')==sample
            assert layout.read_bytes()==sample
            assert len([p for p in out.rglob('*') if p.is_file()])==6
    print('STATIC PASS: EN/RU synthetic host, 4 rejected host mutations, source preserved.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--layout',type=Path)
    cli.add_argument('--out',type=Path)
    cli.add_argument('--lang',choices=('EN','RU'))
    a=cli.parse_args()
    check()
    if not any(vars(a).values()):smoke()
    elif all(vars(a).values()):stage(a.layout,a.out,a.lang)
    else:cli.error('supply all three parameters for staging')
