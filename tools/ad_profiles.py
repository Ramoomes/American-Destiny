"""Exercise every profile with both text sets. Run from the repository root."""
import contextlib,io,itertools,json,re,hashlib
from ad_build import MODULES,BASE,VERSION,assemble,check,archive
from pathlib import Path

receipt={'version':VERSION,'base':BASE,'engine_tested':False,'profiles':[]}
for bits in itertools.product([False,True],repeat=len(MODULES)):
    skip=[k for bit,k in zip(bits,MODULES) if bit]
    for wide in (False,True):
        profile={'without':skip,'grid':wide}
        for lang in ('EN','RU'):
            files=assemble(lang,wide,skip)
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                loc=check(files)
            profile['counts']=buf.getvalue().strip()
            logic={k:v for k,v in files.items() if k.endswith('.txt')}
            if lang=='EN':keys,scripts=loc,logic
            else:assert keys==loc and scripts==logic
            missions='\n'.join(v for k,v in logic.items() if k.startswith('missions/'))
            ids=re.findall(r'^    (ad_\w+) =',missions,re.M)
            assert len(ids)==(68 if 'history' in skip else 78)
            if wide:assert set(ids)==column
            else:column=set(ids)
            if 'states' not in skip:
                actual=re.findall(r'^    ad_project_([a-z]{2}) =',files['decisions/ad_lab.txt'],re.M)
                assert len(set(actual))==51
            z=archive(files)
            assert z==archive(files)
            profile[lang]=hashlib.sha256(z).hexdigest()
        receipt['profiles'].append(profile)
Path('tests/g2-static/AD_PROFILES.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(len(receipt['profiles'])*2,'archives verified')
