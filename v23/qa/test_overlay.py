"""Reproduce the pinned technical correction, fail-closed cases and installer edge case.
Stdlib only. Pass --repo if running outside the project root. No EU4 invocation."""
import argparse, hashlib, importlib.util, json, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def run(repo):
 sys.path.insert(0,str(repo/'tests/autonomous/script'));sys.path.insert(0,str(HERE.parent));sys.path.insert(0,str(HERE))
 from static import parse
 from technical import apply,TARGETS
 from verify_technical import load,verify
 def isolate(path):
    spec=importlib.util.spec_from_file_location('ad_installer',path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod.isolate
 out={'method':'Pinned ZIP bytes + offline AST/mutation checks; EU4 not run.','profiles':{},'negative_controls':{}}
 rows=(repo/'v22/SHA256SUMS').read_text().splitlines()
 for row in rows:
    sha,path=row.split()
    z=repo/path
    assert hashlib.sha256(z.read_bytes()).hexdigest()==sha
    f=load(z);before=f.copy();exp='Experimental' in z.name
    apply(f,'Experimental' if exp else 'Safe','RU_GEKS' if 'RU' in z.name else 'EN')
    assert set(before)==set(f)
    expected={p:(v.replace(b'secede_province',b'cede_province') if exp and p in TARGETS else v) for p,v in before.items()}
    assert f==expected,'bytes changed outside approved command swaps'
    out['profiles'][z.name]={'sha256_v22':sha,'identical_except_command_spelling':True,'changed_files':[p for p in sorted(f) if f[p]!=before[p]],'count':sum(v.count(b'secede_province') for v in before.values() if isinstance(v,bytes)), 'structural_checks':verify(f,exp)}
    if 'EN_Experimental' in z.name:
      def neg(label,fn):
       try: fn()
       except ValueError as e: out['negative_controls'][label]=str(e)
       else: raise AssertionError('MUTANT SURVIVED: '+label)
      def edit(source,path,old,new):
       assert old in source[path],repr(old)
       mutant=source.copy();mutant[path]=mutant[path].replace(old,new,1);return mutant
      neg('foreign recipient rejected before patch',lambda:apply(edit(before,'events/ad_21.txt',b'893 = { secede_province = USA }',b'893 = { secede_province = FRA }'),'Experimental','EN'))
      neg('incorrect source province rejected',lambda:apply(edit(before,'events/ad_21.txt',b'893 = { secede_province = USA }',b'999 = { secede_province = USA }'),'Experimental','EN'))
      neg('post-patch recurrence of old command rejected',lambda:verify(edit(f,'events/ad_21.txt',b'893 = { cede_province = USA }',b'893 = { secede_province = USA }'),True))
      neg('territorial transfer in Safe rejected',lambda:verify(f,False))
      neg('fabricated trigger use detected',lambda:verify(edit(f,'missions/ad_v2.txt',b'icon = ad_ext_open_door',b'icon = ad_ext_open_door\n        invented_wrapper = { ad_ext_open_door = yes }'),True))
      neg('lost one-shot guard rejected',lambda:verify(edit(f,'missions/ad_v2.txt',b'NOT = { has_country_flag = ad_constitution_rewarded }',b'NOT = { has_country_flag = fictitious_guard }'),True))
      neg('unbound convention rejected',lambda:verify(edit(f,'missions/ad_v2.txt',b'country_event = { id = american_destiny.1 }',b'country_event = { id = american_destiny.999999 }'),True))
 sample=b'usa_missions_main={potential={tag=USA}} other_series={ slot=3 }\n'
 old=isolate(repo/'v22/install.py')(sample);new=isolate(repo/'v23/install.py')(sample)
 keys=lambda content:[n.key for n in parse(content.decode()).children()]
 assert keys(old)==[] and keys(new)==['other_series']
 out['installer_same_line_fixture']={'input':'synthetic same-line independent series','v22_visible_series':keys(old),'v23_visible_series':keys(new),'old_bug_reproduced':True,'fixed_on_fixture':True}
 return out
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[2]);args=ap.parse_args()
 print(json.dumps(run(args.repo.resolve()),indent=2,ensure_ascii=False))
