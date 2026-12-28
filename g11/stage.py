"""Build a private, disposable copy. Never writes to a playset or game installation."""
import argparse, hashlib, re, shutil, tempfile, zipfile
from pathlib import Path
from panel import HERE, ROOT, ASSETS, panel, loc
from package import MOD, safe_name
from install import install, blocks

LAYOUT='interface/countrygovernmentview.gui'
PINS={Path(p).stem:checksum for checksum,p in (line.split() for line in (ROOT/'v24/SHA256SUMS').read_text().splitlines())}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def attach(raw,fragment):
    if b'ad_g10_' in raw.lower() or b'ad_24_congress_window' in raw or b'\0' in raw:
        raise ValueError('duplicate, legacy or binary host')
    # Ignore commented examples and quoted braces, preserve original byte offsets.
    clean=re.sub(rb'#[^\r\n]*|"(?:[^"\\]|\\.)*"',lambda m:b' '*len(m[0]),raw)
    if b'"' in clean:raise ValueError('unterminated quote')
    _,items=blocks(raw)
    matches=[]
    for i,(kind,start,end,parent) in enumerate(items):
        if kind not in (b'windowType',b'containerWindowType') or parent is None:continue
        if items[parent][0]!=b'guiTypes' or items[parent][3] is not None:continue
        inner=bytearray(clean[start+1:end])
        for _,a,b,owner in items:
            if owner==i:inner[a-start-1:b-start]=b' '*(b-a+1)
        names=list(re.finditer(rb'\bname\s*=',inner))
        for m in names:
            if re.match(rb'\s*(?:"countrygovernmentview"|countrygovernmentview(?=[\s}]))',raw[start+1+m.end():]):
                if len(names)!=1:raise ValueError('ambiguous parent name')
                matches.append(end)
    if len(matches)!=1:raise ValueError('expected one countrygovernmentview in guiTypes')
    pos=matches[0]
    return raw[:pos]+b'\n'+fragment.encode('ascii')+raw[pos:]

def stage(profile,game,out,layout=None,expected=None,x=535,y=64,width=1280,height=720,scale=1.0,extra=None):
    game=game.resolve(strict=True)
    if out.exists() or out.is_symlink() or any(out.resolve().is_relative_to(d) for d in [ROOT,game]):
        raise ValueError('choose a new private staging directory outside game and repo')
    if profile not in PINS:raise ValueError('unknown profile')
    lang='RU' if '_RU_' in profile else 'EN'
    src=ROOT/'dist'/(profile+'.zip')
    if digest(src.read_bytes())!=PINS[profile]:raise ValueError('source ZIP changed')
    additions={}
    if layout:
        if layout.name.lower()!='countrygovernmentview.gui':raise ValueError('wrong GUI file')
        raw=layout.read_bytes()
        if digest(raw)!=expected:raise ValueError('effective GUI hash changed')
        if not (0.5<=scale<=3 and x>=0 and y>=0 and (x+480)*scale<=width and (y+512)*scale<=height):
            raise ValueError('panel would exceed viewport')
        gui,rules,gfx,labels,_=panel(x,y)
        additions={LAYOUT:attach(raw,gui),'common/custom_gui/ad_g10.txt':rules.encode(),
                   'interface/ad_g10.gfx':gfx.encode(),'localisation/ad_g10_l_english.yml':loc(labels,lang)}
        for k in ASSETS:
            name=f'ad_g10_{k}.dds'
            additions['gfx/interface/'+name]=(HERE/'art'/name).read_bytes()
    if not additions and not extra:raise ValueError('select a laboratory')
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        with zipfile.ZipFile(src) as z:
            if not all(map(safe_name,z.namelist())):raise ValueError('unsafe ZIP')
            z.extractall(tmp)
        mods=tmp/'mod'
        install(tmp/profile,game,mods)
        root=mods/MOD
        if extra:
            if 'Experimental' not in profile:raise ValueError('Experimental only')
            from native import apply
            apply(extra,root,game,lang)
        for name,data in additions.items():
            path=root/name
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        if layout and digest(layout.read_bytes())!=expected:raise ValueError('host changed during build')
        # Reserve exclusively. A failed copy leaves no launchable descriptor.
        out.mkdir(parents=True,exist_ok=False)
        try:
            shutil.copytree(root,out/MOD)
            shutil.copyfile(mods/(MOD+'.mod'),out/(MOD+'.mod'))
        except Exception:
            shutil.rmtree(out)
            raise

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('profile',choices=list(PINS))
    p.add_argument('game',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--layout',type=Path)
    p.add_argument('--expected')
    for key,default in [('width',1280),('height',720),('x',535),('y',64),('scale',1.0)]:
        p.add_argument('--'+key,type=type(default),default=default)
    p.add_argument('--extra',choices=['civic','ports','institutions','privileges','scaled','split','federal','mercantile'])
    a=p.parse_args()
    if bool(a.layout)!=bool(a.expected):p.error('provide both --layout and --expected (SHA-256)')
    stage(**vars(a))
