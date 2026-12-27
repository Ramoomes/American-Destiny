"""End-to-end runner test on isolated synthetic ZIP, not an actual game archive."""
import tempfile,unittest,zipfile,sys,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'script'))
from mutations import DATA,D
from run import sha
class Test(unittest.TestCase):
    def test_good_mutation_restored(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);zipname='American_Destiny_2.2_EN_Safe.zip';archive=p/zipname
            manifest=p/'SHA256SUMS';data=dict(DATA)
            data['interface/test.gfx']='spriteTypes = { spriteType = { name = "GFX_test" texturefile = "gfx/interface/test.tga" } }'
            from PIL import Image
            import io
            f=io.BytesIO();Image.new('RGB',(32,32),(40,100,180)).save(f,format='TGA')
            data['gfx/interface/test.tga']=f.getvalue()
            keys=['ad_start_title','ad_start_desc','ad_next_title','ad_next_desc','ad_other_title','ad_other_desc','ad_test_title','ad_test_desc','ad_buff','ad_constitution','ad_constitution_desc']
            data['localisation/ad_l_english.yml']='\ufeffl_english:\n'+''.join(f' {k}:0 "Synthetic {k}"\n' for k in keys)
            def make(bad=False):
                with zipfile.ZipFile(archive,'w') as z:
                    for name,value in data.items():
                        if bad and name==D:value=value.replace('ad_unlocked = yes','ad_ext_open_door = yes')
                        z.writestr('payload/american_destiny_v22/'+name,value.encode() if isinstance(value,str) else value)
                manifest.write_text(sha(archive)+'  '+zipname+'\n')
            def run(label):
                out=p/label
                q=subprocess.run([sys.executable,str(HERE/'run.py'),'--repo',str(p),'--version','2.2','--package',str(archive),'--manifest',str(manifest),'--out',str(out),'--group','script','--group','graphics','--group','regression'],text=True,capture_output=True)
                assert (out/'report.json').exists(), (q.returncode, q.stdout, q.stderr)
                return q.returncode,json.loads((out/'report.json').read_text())
            make();a,good=run('good');self.assertEqual(a,0,[x for x in good['findings'] if x['status']=='FAIL'])
            make(True);a,bad=run('mutation');self.assertEqual(a,1);self.assertTrue(any(x['check']=='resolve.trigger' and x['status']=='FAIL' for x in bad['findings']))
            make();a,back=run('restored');self.assertEqual(a,0,[x for x in back['findings'] if x['status']=='FAIL'])
            print('End-to-end good → missing trigger FAIL → restored good; archive real ZIP + three actual validator processes')
if __name__=='__main__':unittest.main(verbosity=2)
