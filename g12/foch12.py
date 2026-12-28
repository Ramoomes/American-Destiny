"""Offline checks of literal predicates, not event queues or province scopes."""
from common12 import *
from stage12 import build
from stage import digest
import json,os,subprocess,tempfile,itertools,shutil
from check12 import synthetic
from union import FREE

def cases(mod):
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        game=synthetic(tmp)
        build(next(iter(PINS)),game,tmp/'war')
        shutil.copytree(tmp/'war'/MOD,mod)
    split=(mod/T).read_text()
    assert FREE in body(split,'ad_24_can_union_settlement')
    bound=no(flag('ad_12_bound'))
    assert bound in body(split,'ad_24_can_union_settlement')
    vote=(mod/'events/ad_v04_events.txt').read_text().split('name = ad_12_concede trigger = { ')[1].split(' } if =')[0]
    # Foch does not model AI. Exercise the remaining guard.
    vote=vote.replace('ai = no ','').replace('tag = USA ','')
    tests={}
    def case(name,setup,cond,expected):
        check=cond if expected else 'NOT = { AND = { '+cond+' } }'
        tests[name]=f'test = {{\n name = {name}\n time = 1776.7.4 tag = USA\n effect = {{ {setup} }}\n expect = {{ {check} }}\n}}\n'
    for i,flags in enumerate(itertools.product([0,1],repeat=4)):
        setup='set_country_flag = ad_v04_union_crisis '+' '.join('set_country_flag = ad_'+k for k,v in zip(['g10_departed','g10_readmitted','g10_partition','12_bound'],flags) if v)
        case('settle_'+str(i),setup,bound+' '+FREE,(not flags[0] or any(flags[1:3])) and not flags[3])
    for i,(n,broken,voted) in enumerate(itertools.product(range(5),[0,1],[0,1])):
        setup=f'set_country_flag = ad_g2_federal_act_done set_variable = {{ which = ad_21_rift value = {n} }}'
        if broken:setup+=' set_country_flag = ad_21_break'
        if voted:setup+=' set_country_flag = ad_v04_union_choice'
        case('concede_'+str(i),setup,vote,n<4 and broken and not voted)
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
        for k in ('settle','concede'):
            selected={n:t for n,t in tests.items() if n.startswith(k+'_')}
            source='\n'.join(selected.values()).encode()
            (mod/'tests/candidate.txt').write_bytes(source)
            result=subprocess.run([binary,'test',mod,'--offline','--format','json','--out',path/k],env=env,capture_output=True,timeout=100)
            f=path/k/'result.json'
            if not f.exists():raise RuntimeError(result.stderr.decode()[-600:]+result.stdout.decode()[-1300:])
            doc=json.loads(f.read_text())
            assert doc['layer']=='offline' and not doc.get('not_run')
            rows={v['node']['name']['named']:v['outcome'] for v in doc['results']}
            assert set(rows)==set(selected) and len(rows)==len(doc['results'])
            batches[k]=dict(tests_sha256=digest(source),results=rows,exit_code=result.returncode)
            print(k,{outcome:list(rows.values()).count(outcome) for outcome in set(rows.values())})
        assert sum(len(b['results']) for b in batches.values())==len(tests)==36
        summary=dict(tool=version,layer='offline',binary_sha256=digest(binary.read_bytes()),batches=batches)
        (HERE/'foch.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
        if any(b['exit_code'] or set(b['results'].values())!={'pass'} for b in batches.values()):
            raise RuntimeError('inspect foch.json')
if __name__=='__main__':main()
