"""Build v2.3 solely from pinned v2.2 releases plus reviewed local overlays.
Never modifies the four source archives. No network or game installation.
"""
from pathlib import Path, PurePosixPath
from collections import Counter
import argparse, hashlib, importlib, json, sys, zipfile
from io import BytesIO
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MOD="american_destiny_v23"
OLD="american_destiny_v22"
BASE="4d117e63fdd70dbf11cdd60577a09a8d57f5b05f"
EXPECTED={
"EN_Experimental":"d77a9c07c9bf6e0943496d411720a6ffbf15a2be4f7484415f20ee8024677401",
"EN_Safe":"c9320f64d91e668e0e7b97e9990d5d9f50e4f4dbe78f0ba00c5d54ace38c7c03",
"RU_GEKS_Experimental":"a7924b7556ed3c1a90af6de83e6587dd89558a4bfb9c9c46628a7eef0507feaf",
"RU_GEKS_Safe":"cb5a839ca292d441bf1dfe267cb18baf261823d14c797ea03507344a9311f9cd"}
def sha(data):return hashlib.sha256(data).hexdigest()
def sha_file(path):return sha(path.read_bytes())
def safe_name(n):
    p=PurePosixPath(n)
    return n==p.as_posix() and not p.is_absolute() and '..' not in p.parts and '\\' not in n and ':' not in n
def read_base(variant):
    src=ROOT/'dist'/f'American_Destiny_2.2_{variant}.zip'
    assert sha_file(src)==EXPECTED[variant],src
    prefix=src.stem+'/'
    result={}
    with zipfile.ZipFile(src) as z:
        assert not z.testzip()
        seen=set()
        for name in z.namelist():
            assert safe_name(name) and name.startswith(prefix) and name not in seen,name
            seen.add(name)
            if name.startswith(prefix+OLD+'/'):
                rel=name[len(prefix+OLD+'/'):]
                assert safe_name(rel),name
                result[rel]=z.read(name)
    assert len(result)>100 and 'missions/ad_v2.txt' in result and 'descriptor.mod' in result
    return result
def fixed_modifiers(files):
    for path in ('common/event_modifiers/ad_21.txt','common/event_modifiers/ad_v2.txt'):
        # Require exactly one known defect in each original file. No global replacements elsewhere.
        raw=files[path]
        import re
        new,n=re.subn(rb'(?<![\w])ship_cost(?=\s*=)',b'global_ship_cost',raw)
        assert n==1,(path,n)
        files[path]=new
def checksum_manifest(data):
    return ''.join(f'{sha(v)}  {k}\n' for k,v in sorted(data.items())).encode('ascii')
def zip_bytes(entries):
    with BytesIO() as b:
        with zipfile.ZipFile(b,'w') as z:
            for path,data in sorted(entries.items()):
                assert safe_name(path)
                zi=zipfile.ZipInfo(path,(1980,1,1,0,0,0))
                zi.create_system=3;zi.external_attr=0o100644<<16
                z.writestr(zi,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        return b.getvalue()
def write_immutable(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.read_bytes()!=data:
        raise FileExistsError(f'{path} differs; use a new output directory or explicitly remove a local candidate')
    path.write_bytes(data)
def build(target,metadata,overlays):
    records={}
    packages={}
    for variant in EXPECTED:
        edition=variant.rsplit('_',1)[-1]
        lang='EN' if variant.startswith('EN') else 'RU'
        files=read_base(variant)
        original=files.copy()
        for module in overlays:
            # extension is explicit; each module is deterministic and gets the edition and language.
            importlib.import_module(module).apply(files,edition,lang)
        fixed_modifiers(files)
        files['descriptor.mod']=f'name="American Destiny 2.3 {edition} {lang}"\nversion="2.3-rc1"\nsupported_version="1.37.5"\n'.encode('ascii')
        name=f'American_Destiny_2.3_{variant}'
        payload={MOD+'/'+k:v for k,v in files.items()}
        payload[MOD+'.mod']=files['descriptor.mod']+f'path="mod/{MOD}"\n'.encode('ascii')
        payload['install.py']=(HERE/'install.py').read_bytes()
        payload['README.md']=(HERE/'README.md').read_bytes()
        payload['SHA256SUMS.txt']=checksum_manifest(payload)
        archive=zip_bytes({name+'/'+k:v for k,v in payload.items()})
        # CRC + exact extracted bytes independently of creation.
        with zipfile.ZipFile(BytesIO(archive)) as z:
            assert z.testzip() is None
            assert {k[len(name)+1:]:z.read(k) for k in z.namelist()}==payload
        fname=name+'.zip'
        packages[fname]=archive
        records[variant]={'base_sha256':EXPECTED[variant],'archive':fname,'archive_sha256':sha(archive),
         'archive_bytes':len(archive),'files':{k:sha(v) for k,v in sorted(payload.items())},
         'game_delta':{k:{'before':sha(original[k]) if k in original else None,'after':sha(files[k]) if k in files else None}
                       for k in sorted(original.keys()|files.keys()) if original.get(k)!=files.get(k)}}
        write_immutable(target/fname,archive)
    # Preserve the inherited Helper scoping but package a separate v23 copy.
    helper={p.name:p.read_bytes() for p in (HERE/'helper').iterdir() if p.is_file()}
    helper['SHA256SUMS']=''.join(f'{sha(v)}  dist/{n}\n' for n,v in sorted(packages.items())).encode('ascii')
    helper.update(packages)
    hname='American_Destiny_2.3_Test_Helper'
    hzip=zip_bytes({hname+'/'+k:v for k,v in helper.items()})
    with zipfile.ZipFile(BytesIO(hzip)) as z:
        assert z.testzip() is None
        for k,v in packages.items():assert z.read(hname+'/'+k)==v
    write_immutable(target/(hname+'.zip'),hzip)
    info={'version':'2.3-rc1','base_commit':BASE,'overlays':list(overlays),'variants':records,'helper':{'archive':hname+'.zip','sha256':sha(hzip),'bytes':len(hzip)},'scope':'static candidate; runtime not implied'}
    manifest=(json.dumps(info,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode('utf8')
    write_immutable(metadata/'manifest.json',manifest)
    write_immutable(metadata/'SHA256SUMS',''.join(f'{r["archive_sha256"]}  dist/{r["archive"]}\n' for k,r in sorted(records.items())).encode('ascii'))
    print({k:len(r['game_delta']) for k,r in records.items()})
    return info
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT/'dist')
    p.add_argument('--metadata',type=Path,default=HERE)
    p.add_argument('--overlays',nargs='*',default=None,help='Developer staging only; default from pinned overlays.json')
    a=p.parse_args()
    overlays=json.loads((HERE/'overlays.json').read_text()) if a.overlays is None else a.overlays
    if a.overlays is None and len(overlays)<4:
        p.error('work-in-progress: default release build disabled until all four overlays are integrated')
    if a.overlays is not None and (a.out.resolve()==(ROOT/'dist').resolve() or a.metadata.resolve()==HERE):
        p.error('development overlay overrides require isolated --out and --metadata')
    build(a.out,a.metadata,overlays)
if __name__=='__main__': main()
