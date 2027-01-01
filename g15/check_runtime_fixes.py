"""Regression for G15.2 with optional exact parent checkout comparison.

Run: python -B g15/check_runtime_fixes.py --baseline /path/to/f590a5b
Only synthetic hosts; no EU4 runtime or licensed files are used.
"""
import argparse,contextlib,io,json,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from stage15 import stage,base,FULL,prior,MOD,hashes
from check15 import synthetic,snapshot,missions
from runtime_fixes import corrected_missions,peace_blocks,verified_locations,TRADE,OLD,NEW
from tools.ad_geks_codec import convert,mapping


def rejected(fn,*args):
    try:fn(*args)
    except (ValueError,FileNotFoundError):return 1
    raise AssertionError('invalid input accepted')


def run(baseline):
    results=[]; negatives=0
    with TemporaryDirectory() as work:
        tmp=Path(work); game=synthetic(tmp)
        (game/'interface/provinceview.gui').write_text('guiTypes = { windowType = { name = "provinceview" windowType = { name = "province_window" } } }')
        before=snapshot(game)
        node_file=tmp/'nodes.txt'
        node_file.write_text('canton={location=1371}\n nippon={location=1376}\nphilippines={location=1397}\nother={location=2000}')
        verified_locations(node_file)
        original=node_file.read_text(); node_file.write_bytes(b"# caf\xe9\n"+original.encode("ascii")); verified_locations(node_file)
        node_file.write_text(original.replace('1371','1372')); negatives+=rejected(verified_locations,node_file)
        node_file.write_text(original+'\ncanton={location=1371}');negatives+=rejected(verified_locations,node_file)
        node_file.write_text(original.replace('nippon','elsewhere'));negatives+=rejected(verified_locations,node_file)
        node_file.write_text(original.replace('location=1371','location=1371 location=5'));negatives+=rejected(verified_locations,node_file)
        node_file.write_text(original.replace('location=1371','location>=1371'));negatives+=rejected(verified_locations,node_file)
        for profile in sorted(base.PROFILES):
            combos=[[]] if profile.endswith('_Safe') else [[],['war'],['civic','foreign','war','gui','province'],prior.COMBINED,FULL]
            for combo in combos:
                out=tmp/f'new-{len(results)}'; old_out=tmp/f'old-{len(results)}'
                with contextlib.redirect_stdout(io.StringIO()):new=stage(profile,game,out,combo,fixture=True)
                root=out/MOD
                assert missions(root)==87
                assert new['g15_2_runtime_fixes']['merchant_predicates']==2
                assert new['g15_2_runtime_fixes']['trade_locations_verified_on_host'] is False
                assert new['g15_2_runtime_fixes']['trade_locations']==TRADE
                fixed=(root/'missions/ad_v2.txt').read_bytes(); assert fixed.count(NEW)==2 and OLD not in fixed
                before_missions=fixed.replace(NEW,OLD)
                assert corrected_missions(before_missions)==fixed
                negatives+=rejected(corrected_missions,before_missions.replace(OLD,NEW,1))
                negatives+=rejected(corrected_missions,before_missions+b'\n'+OLD)
                negatives+=rejected(corrected_missions,before_missions.replace(b'ad_ext_open_door = {',b'ad_wrong_open_door = {',1))
                expected={'ad_12_union','ad_12_independence'} if 'war' in combo else {'ad_12_union','ad_12_independence','ad_12_consolidate'} if 'south' in combo else set()
                peace_dir=root/'common/peace_treaties'
                assert not (peace_dir/'ad_12.txt').exists()
                assert {p.stem for p in peace_dir.glob('ad_12_*.txt')}==expected
                assert set(new['g15_2_runtime_fixes']['peace_files'])==expected
                old_receipt=None; changed=[]
                if baseline:
                    # The untouched parent is a separate Python process, so its imports cannot pick up current code.
                    proc=subprocess.run([sys.executable,'-B','-c',
                        'import sys;sys.path.insert(0,sys.argv[1]);from stage15 import stage;from pathlib import Path;stage(sys.argv[2],Path(sys.argv[3]),Path(sys.argv[4]),sys.argv[5:],fixture=True)',
                        str(baseline/'g15'),profile,str(game),str(old_out),*combo],capture_output=True,text=True)
                    assert proc.returncode==0,proc.stderr
                    old=old_out/MOD;old_receipt=json.loads((old_out/'receipt.json').read_bytes());a=hashes(old);b=hashes(root)
                    assert a==old_receipt['files'] and b==new['files'] and new['events']==old_receipt['events']
                    assert (old/'missions/ad_v2.txt').read_bytes()==before_missions
                    changed=['missions/ad_v2.txt']; removed=set();added=set()
                    if expected:
                        raw=(old/'common/peace_treaties/ad_12.txt').read_bytes(); blocks=peace_blocks(raw,[x.removeprefix('ad_12_') for x in expected]); assert set(blocks)==expected
                        assert b''.join(blocks.values())==raw
                        for key,payload in blocks.items():
                            assert (peace_dir/(key+'.txt')).read_bytes()==payload
                            added.add('common/peace_treaties/'+key+'.txt')
                        removed.add('common/peace_treaties/ad_12.txt')
                        negatives+=rejected(peace_blocks,raw+raw,tuple(x.removeprefix('ad_12_') for x in expected))
                        negatives+=rejected(peace_blocks,raw+b'\nunknown = {}',tuple(x.removeprefix('ad_12_') for x in expected))
                        negatives+=rejected(peace_blocks,raw.rstrip()[:-1],tuple(x.removeprefix('ad_12_') for x in expected))
                    if 'gui' in combo:
                        loc='localisation/ad_15_l_english.yml';orig=(old/loc).read_bytes();actual=(root/loc).read_bytes()
                        assert orig.count('−'.encode())==4 and actual==orig.replace('−'.encode(),b'-');changed.append(loc)
                        plain=actual.decode('utf-8-sig');
                        if 'RU' in profile:plain=convert(plain,mapping(),'decode')
                        for i in range(4):
                            key=f'ad_15_industry_r{i}_desc_0:0 '
                            vals=[v for v in plain.splitlines() if key in v];assert len(vals)==1 and ('налог -1,5%' if 'RU' in profile else 'tax -1.5%') in vals[0]
                    assert set(a)-set(b)==removed and set(b)-set(a)==added
                    assert {k for k in set(a)&set(b) if a[k]!=b[k]}==set(changed)
                assert snapshot(game)==before
                results.append({'profile':profile,'layers':combo,'events':new['events'],'missions':78,'mission_edges':87,'allowed_changed_files':changed,'peace_definitions':sorted(expected),'parent_compared':bool(baseline),'unrelated_changes':0 if baseline else None})
                print(len(results),profile,combo,'PASS',flush=True)
    return {'scope':'synthetic hosts only','profiles':results,'negative_controls':negatives,'static':'PASS','engine':'NOT TESTED','visual':'NOT TESTED','geks_live':'NOT TESTED'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if not (a.baseline/'g15/stage15.py').is_file():raise SystemExit('exact baseline source required')
    report=run(a.baseline.resolve());a.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
