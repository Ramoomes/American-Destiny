"""Offline reproducible G09 developer packages. Supply an empty --out for staging."""
import argparse, json, re, zipfile
from pathlib import Path
from io import BytesIO
from package import ROOT, HERE, PIN, MOD, INPUTS, base, sha, checksum_manifest, zip_bytes, write_immutable
import congress


def build(out,meta):
    variants, common = {}, None
    for path,digest in INPUTS.items():
        suffix = path.split('2.3_')[1][:-4]
        lang = 'RU' if suffix.startswith('RU') else 'EN'
        edition = suffix.split('_')[-1]
        name = 'American_Destiny_2.4_'+suffix
        files = base(path)
        before = files.copy()
        ledger = congress.apply(files,lang)
        if common is not None and ledger!=common:
            raise ValueError('variant-specific decision, review before factoring')
        common = ledger
        files['descriptor.mod'] = (f'name="American Destiny 2.4 {edition} {lang}"\n'
                                  'version="2.4-dev1"\nsupported_version="1.37.5"\n').encode()
        payload = {MOD+'/'+key:v for key,v in files.items()}
        payload[MOD+'.mod'] = files['descriptor.mod']+f'path="mod/{MOD}"\n'.encode()
        for item in ('install.py','README.md'):
            payload[item]=(HERE/item).read_bytes()
        payload['SHA256SUMS.txt']=checksum_manifest(payload)
        archive=zip_bytes({name+'/'+k:v for k,v in payload.items()})
        with zipfile.ZipFile(BytesIO(archive)) as z:
            assert z.testzip() is None
            assert {k[len(name)+1:]:z.read(k) for k in z.namelist()}==payload
        write_immutable(out/(name+'.zip'),archive)
        variants['dist/'+name+'.zip']=dict(base=path,base_sha256=digest,sha256=sha(archive),
            bytes=len(archive),changed={k:sha(v) for k,v in files.items() if before.get(k)!=v})
    registry=(ROOT/'v23/visual.csv').read_text()
    for eid,picture in re.findall(r'id = (american_destiny\.\d+)\s+picture = (\w+)',files['events/ad_24.txt'].decode()):
        texture, = {row.split(',')[3] for row in registry.splitlines() if row.split(',')[2]==picture}
        registry+=f'event,{eid},{picture},{texture}\n'
    write_immutable(meta/'visual.csv',registry.encode())
    for key,obj in [('manifest',dict(revision=PIN,version='2.4-dev1',variants=variants)),('transactions',common)]:
        write_immutable(meta/(key+'.json'),(json.dumps(obj,indent=2,sort_keys=True)+'\n').encode())
    write_immutable(meta/'SHA256SUMS',''.join(v['sha256']+'  '+p+'\n' for p,v in variants.items()).encode())
    print('Verified',len(variants),'archives,',len(common),'shared transactions')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=ROOT/'dist')
    cli.add_argument('--metadata',type=Path,default=HERE)
    a=cli.parse_args()
    build(a.out,a.metadata)
