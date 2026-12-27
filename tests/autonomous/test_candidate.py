"""Candidate guardrails. Deliberately alter scratch fixtures only; no release ZIP is modified."""
import hashlib,sys,unittest,tempfile,subprocess,json
from pathlib import Path
from candidate import verify_layout,MOD
HERE=Path(__file__).resolve().parent
def layout_fixture(t):
    z=Path('American_Destiny_2.3_EN_Safe.zip');root=t/z.stem;mod=root/MOD
    descriptor=b'name="American Destiny 2.3 Safe EN"\nversion="2.3-rc1"\nsupported_version="1.37.5"\n'
    contents={MOD+'.mod':descriptor+('path="mod/'+MOD+'"\n').encode(),MOD+'/descriptor.mod':descriptor,
              MOD+'/missions/ad_v2.txt':b'a = { }',MOD+'/localisation/ad_v2_l_english.yml':b'',
              MOD+'/common/event_modifiers/ad_21.txt':b'ad_21_works_steel = { global_ship_cost = -0.025 }',
              MOD+'/common/event_modifiers/ad_v2.txt':b'ad_v2_yards = { global_ship_cost = -0.05 }',
              MOD+'/events/e.txt':b'# cede_province = USA\n', 'install.py':b'', 'README.md':b''}
    for path,b in contents.items():
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    (root/'SHA256SUMS.txt').write_text(''.join(hashlib.sha256(b).hexdigest()+'  '+k+'\n' for k,b in contents.items()))
    return root,mod,z
class Candidate(unittest.TestCase):
    def test_layout_triplets(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp);r,m,z=layout_fixture(t)
            def failures():return {x['check'] for x in verify_layout(t,m,z,'EN_Safe') if x['status']=='FAIL'}
            self.assertFalse(failures())
            for path,bad,want in [
                (m/'descriptor.mod',b'version="2.2"','candidate.descriptor_pair'),
                (r/'README.md',b'changed byte','candidate.member_hashes'),
                (r/'SHA256SUMS.txt',b'','candidate.member_hashes'),
                (m/'events/e.txt',b'957={cede_province=USA}','candidate.territorial_transfer_profile'),
                (m/'events/e.txt',b'957={secede_province=USA}','candidate.territorial_transfer_profile'),
                (m/'common/event_modifiers/ad_v2.txt',b'ad_v2_yards = { ship_cost = -0.05 }','invalid.ship_cost')]:
                original=path.read_bytes();path.write_bytes(bad);self.assertIn(want,failures(),path);path.write_bytes(original);self.assertFalse(failures())
    def test_exp_transfer_count_requires_numeric_scope_and_recipient(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp);r,m,z=layout_fixture(t)
            for name,count in [('ad_21.txt',14),('ad_v2_external.txt',4)]: (m/'events'/name).write_text('957 = { cede_province = USA }\n'*count)
            def status():return next(x['status'] for x in verify_layout(t,m,z,'EN_Experimental') if x['check']=='candidate.territorial_transfer_profile')
            self.assertEqual(status(),'STATIC PASS')
            p=m/'events/ad_21.txt';old=p.read_bytes()
            for b in [old.replace(b'957',b'ROOT',1),old.replace(b'USA',b'FRA',1),old+b'958 = { cede_province = USA }',old.replace(b'cede_province',b'secede_province',1)]:
                p.write_bytes(b);self.assertEqual(status(),'FAIL')
            p.write_bytes(old);self.assertEqual(status(),'STATIC PASS')
    def test_no_old_zip_in_candidate_run(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);out=p/'results'
            proc=subprocess.run([sys.executable,str(HERE/'run.py'),'--repo',t,'--package',str(p/'American_Destiny_2.2_EN_Safe.zip'),'--group','archive','--out',str(out)],capture_output=True)
            r=json.loads((out/'report.json').read_text());self.assertEqual(proc.returncode,1);self.assertEqual(r['packages'],[]);self.assertTrue(any(row['check']=='candidate.edition_set' and row['status']=='FAIL' for row in r['findings']))
    def test_automatic_discovery_requires_four(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);out=p/'r';(p/'dist').mkdir();(p/'dist/American_Destiny_2.3_EN_Safe.zip').write_bytes(b'')
            subprocess.run([sys.executable,str(HERE/'run.py'),'--repo',t,'--group','archive','--out',str(out)],capture_output=True)
            r=json.loads((out/'report.json').read_text());self.assertTrue(any(x['status']=='FAIL' and x['check']=='candidate.edition_set' and 'RU_GEKS_Experimental' in x['message'] for x in r['findings']))
    def test_literal_sprite_lookup(self):
        graphics=HERE/'graphics';sys.path.insert(0,str(graphics))
        try:
            import test_audit as fixtures
            from audit import Audit
            with tempfile.TemporaryDirectory() as t:
                p=Path(t);fixtures.setup(p);reg=p/'v23.csv';reg.write_text('type,id,sprite,path\nmission,ad_a,ad_a,'+fixtures.ART+'\nevent,american_destiny.100,ad_e,'+fixtures.IMG+'\n')
                def failures():return {x['check'] for x in Audit(p,'EN_Safe',None,reg,literal=True).run()['findings'] if x['status']=='FAIL'}
                q=p/fixtures.SREG;old=q.read_bytes();self.assertTrue({'event.picture','mission.icon'}<=failures())
                q.write_bytes(old.replace(b'GFX_ad_a',b'ad_a').replace(b'GFX_ad_e',b'ad_e'))
                self.assertFalse(failures());q.write_bytes(old);self.assertTrue({'event.picture','mission.icon'}<=failures())
        finally:sys.path.remove(str(graphics))
if __name__=='__main__': unittest.main(verbosity=2)
