import tempfile,unittest,zipfile,sys,hashlib
from pathlib import Path
from run import safe_extract,locate_mod,manifest,sha
class ArchiveTests(unittest.TestCase):
    def test_correct_mutation_restore(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);p=r/'valid.zip'
            def make(bad=False):
                with zipfile.ZipFile(p,'w') as z:
                    for nm in ('payload/missions/a.txt','payload/common/a.txt','payload/events/a.txt'):z.writestr(nm,'a = { }')
                    if bad:z.writestr('../escape','no')
            make();target=r/'ok';target.mkdir();self.assertEqual(safe_extract(p,target)[0],3);self.assertEqual(locate_mod(target).name,'payload')
            make(True);target=r/'bad';target.mkdir()
            with self.assertRaises(ValueError):safe_extract(p,target)
            self.assertFalse((r/'escape').exists())
            make();target=r/'restored';target.mkdir();self.assertEqual(safe_extract(p,target)[0],3)
    def test_case_collision(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);p=r/'test.zip'
            with zipfile.ZipFile(p,'w') as z:z.writestr('A.txt','1');z.writestr('a.txt','2')
            with self.assertRaises(ValueError):safe_extract(p,r/'out')
    def test_sha_mutation_restore(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);p=r/'source';p.write_bytes(b'valid');s=sha(p);m=r/'SHA256SUMS';m.write_text(s+'  source\n')
            self.assertEqual(manifest(m)['source'],sha(p));p.write_bytes(b'bad');self.assertNotEqual(manifest(m)['source'],sha(p));p.write_bytes(b'valid');self.assertEqual(manifest(m)['source'],sha(p))
if __name__=='__main__':unittest.main(verbosity=2)
