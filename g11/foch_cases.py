"""Verbatim native trigger fragments only. No assertions about rendering or war."""
import json,os,subprocess,tempfile,itertools,shutil
from pathlib import Path
from panel import HERE,panel
from stage import digest,stage,PINS,MOD
import sys
sys.path.append(str(HERE.parent/'g10'))
from check_native import synthetic
from domain import body
from union import FREE
from native import institution_data

def cases(mod):
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        game=synthetic(tmp)
        profile=next(p for p in PINS if p.endswith('EN_Experimental'))
        stage(profile,game,tmp/'war',extra='split')
        stage(profile,game,tmp/'law',extra='institutions')
        shutil.copytree(tmp/'law'/MOD,mod)
        split=(tmp/'war'/MOD/'common/scripted_triggers/ad_24.txt').read_text()
        assert FREE in body(split,'ad_24_can_union_settlement')
        reforms=(tmp/'law'/MOD/'common/government_reforms/ad_v2.txt').read_text()
    tests={}
    def case(name,setup,cond,expected):
        check=cond if expected else 'NOT = { AND = { '+cond+' } }'
        tests[name]=f'test = {{\n name = {name}\n time = 1776.7.4 tag = USA\n effect = {{ {setup} }}\n expect = {{ {check} }}\n}}\n'
    for name,flags,allowed in [('intact',[],True),('departed',['departed'],False),('courts',['departed','readmitted'],True),('treaty',['departed','partition'],True)]:
        setup='set_country_flag = ad_v04_union_crisis '+' '.join('set_country_flag = ad_g10_'+k for k in flags)
        case('settle_'+name,setup,FREE,allowed)
    for h,s,program in itertools.product(range(5),[2,3],['federalist','republican','none']):
        setup=f'''set_country_flag = ad_federal_laws_rewarded set_country_flag = ad_ext_federalist_debate_rewarded
        set_country_flag = ad_v12_{program}_program set_country_flag = ad_public_credit_rewarded
        set_variable = {{ which = ad_21_house value = {h} }} set_variable = {{ which = ad_21_rift value = {s} }}'''
        expected=[h>=3 or (h==2 and program=='federalist'),h<2 or (h==2 and program=='republican'),h==2,s<3,True,True,False,True,True]
        for i,(_,k,*_) in enumerate(institution_data()):
            gate=body(body(reforms,k),'trigger')
            case(f'reform{i//5}_{i}_{h}_{s}_{program}',setup,gate,expected[i])
    # Check exact display conditions from the real generator for both scales.
    for k in ('house','rift'):
        for i in range(5):
            line,=[l for l in panel()[1].splitlines() if f'name = ad_g10_{k}{i} ' in l]
            gate=body(line,'potential')
            for n in range(5):
                case(f'display_{k}_{i}_{n}',f'set_variable = {{ which = ad_21_{k} value = {n} }}',gate,i==n)
    return tests

def main():
    binary=Path(os.environ['FOCH_BIN']).resolve(strict=True)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)
        mod=path/'model'
        tests=cases(mod)
        (mod/'tests').mkdir(parents=True)
        env={'HOME':d,'PATH':os.environ['PATH']}
        version=subprocess.check_output([binary,'--version'],env=env).decode().strip()
        assert version.splitlines()==['foch-cli 0.0.3','cwt-schema 65c982ce6fb8940ae2c10e244c22ba0bc67943b58ebfe6b7e2057ba7b161b5bf (embedded)']
        batches={}
        for k in ('settle','reform0','reform1','display'):
            selected={n:t for n,t in tests.items() if n.startswith(k+'_')}
            source='\n'.join(selected.values()).encode()
            (mod/'tests/candidate.txt').write_bytes(source)
            result=subprocess.run([binary,'test',mod,'--offline','--format','json','--out',path/k],env=env,capture_output=True,timeout=100)
            f=path/k/'result.json'
            if not f.exists():raise RuntimeError(result.stderr.decode()[-600:]+result.stdout.decode()[:1100])
            doc=json.loads(f.read_text())
            assert doc['layer']=='offline' and not doc.get('not_run')
            rows={v['node']['name']['named']:v['outcome'] for v in doc['results']}
            assert set(rows)==set(selected) and len(rows)==len(doc['results'])
            batches[k]=dict(tests_sha256=digest(source),results=rows,exit_code=result.returncode)
            print(k,{outcome:list(rows.values()).count(outcome) for outcome in set(rows.values())})
        assert sum(len(b['results']) for b in batches.values())==len(tests)==324
        summary=dict(tool=version,layer='offline',binary_sha256=digest(binary.read_bytes()),batches=batches)
        (HERE/'foch.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
        if any(b['exit_code'] or set(b['results'].values())!={'pass'} for b in batches.values()):
            raise RuntimeError('inspect foch.json')
if __name__=='__main__':main()
